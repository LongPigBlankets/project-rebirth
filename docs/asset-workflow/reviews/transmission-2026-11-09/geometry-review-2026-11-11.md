# Transmission G2/G3 independent Blender review — 11 November 2026

## Current addendum: v9 red rings, raised walkway and stairs — ready for owner review

**Zero unresolved critical or major findings.** Personally inspected final G3 front/reverse renders under `.asset-image/transmission-2026-11-11/renders/v9/transmission_g3/`. The silver middle is retained with four dark-red power-industry reinforcing rings. The supported south deck is at Y.45, with three .15 m rises/.30 m treads, continuous stair handholds, an open stair-to-deck transition, closed end barriers and a clear .8 m route along the deck. North access and ground-level instruments remain independently reachable.

Final G3 source `builds/transmission_g3-v9/transmission_g3.blend`, SHA-256 `84e0080bb846aca5d004a397d19579b1919b52b0e0fcc6c9d2a72ffc2cec02b9`, passes **424 access + 8 guard + 83 discrete stair/support/material checks**. The last diagnostic reopens the exact source and tests lift/advance/landing body envelopes, actual sole support, deck beams/legs/feet, tread seats/stringers/feet, handrail posts and ring color. This is a static clearance/support-contact diagnostic, not an articulated gait or structural certification.

Two newly discovered construction findings are closed: **TX-A02, major:** v7 tread-to-stringer gaps .0075/.0075/.0134 m were fixed by inboard stringers and six real tread seats; **TX-A03, major:** two lower handrail posts floating above their supports were extended to the foot pads. In v9 all treads, seats, stringers, lower posts and deck support connections pass unchanged contact tolerances. No obstacle was excluded or clearance threshold relaxed. Evidence: v7/v8/v9 `stair-deck-probe.json` and reusable `.asset-image/transmission-2026-11-11/stair-deck-probe.py`.

G2 final source `builds/transmission_g2-v9/transmission_g2.blend`, SHA-256 `f3fd280bf1d632d565d5b53ffd64aef90e4b60012cf6fe5c285d554d0f7d8f99`, passes **154+7** checks. Its GLB is byte-identical to reviewed v4. Combined final independent checks: **676/676 pass**. Actual final file hashes match all reports. Strict build coverage lists are empty; G3 triangles 28,024 / 16,676 / 11,272 remain within existing budgets. This supersedes older artifact pointers; all earlier mechanism finding closures remain valid. Runtime acceptance/installation remain separate coordinator records.


## Prior addendum: v6 silver-center revision — ready for owner review

**Zero new critical or major findings.** The owner-requested G3 middle guard crown is now existing `Power_SatinSteel`, with four fixed reinforcing rings at X−.48/−.16/+.16/+.48. Personally inspected all four v6 front/reverse renders under `.asset-image/transmission-2026-11-11/renders/v6/{id}/`; G3's silver middle and rings are visible from both directions, while G2 remains visually unchanged.

Reopened final G3 source independently and measured **four rings at every LOD**, correct .365/.415 m inner/outer radii, and the single satin-steel central crown material. Nine additional checks pass in `builds/transmission_g3-v6/silver-ring-probe.json`. The fixed bands clear the internal spindle, plinth, pull rod and aisle. Exact v6 access/probe reports still pass **154+7 G2 / 398+8 G3**, with **576/576** total independent checks including the nine new checks. Both strict build receipts have empty coverage-problem lists; G3 triangles are 27,476 / 16,104 / 10,692 within unchanged budgets. No threshold was relaxed.

Final sources under `.asset-image/transmission-2026-11-11/builds/`: `transmission_g2-v6/transmission_g2.blend`, SHA-256 `7f1288cd69a877426904055225b0fafbf84fc20833d89b2790305e6d71a458ad`; `transmission_g3-v6/transmission_g3.blend`, SHA-256 `1b2f8339b2d5ffcf3e9b27256c1fbf911c82894e3ee4b71b20cafb645e569dd9`. Recomputed hashes match the reports.

G2 v4→v6 GLBs are **byte-identical**, SHA-256 `ee1e5ce8a26df7ae332a256f4cc37d17e5f628cf2b0944622f6434f8ca806bd4`; near/medium/far metrics, style/material mapping, ports, pivots and markers also match. Its rebuild only refreshes shared-builder provenance. This addendum supersedes the v4 artifact pointers below; all prior finding closures remain valid. Runtime/installation approval remains a separate coordinator responsibility.


## Final verdict: ready for owner review — v4

**Zero unresolved critical or major Blender geometry findings.** Independently inspected all four final front/reverse renders and exact-source reports. G2 passes **154 access/mechanism checks + 7 guard/bed checks**; G3 passes **398 + 8**. Total **567/567** passing independent checks. Final `.blend` file hashes were recomputed and match the reports. Both strict build receipts have empty coverage-problem lists and passed fresh source-reopen checks.

| Model | Final source under `.asset-image/transmission-2026-11-11/builds/` | SHA-256 | Height | Triangles near / medium / far |
| --- | --- | --- | --- | --- |
| G2 | `transmission_g2-v4/transmission_g2.blend` | `e87d3fb12a54c88bf8d8e0e766db90573765d47ee78be91e894ff1b568602eae` | 2.60 m | 23,608 / 14,848 / 8,552 |
| G3 | `transmission_g3-v4/transmission_g3.blend` | `677f7ad2bdea2adfe969ef1db1c724ccb0a4c1cbb987b8957db1d1a10e77df92` | 3.20 m | 26,620 / 15,488 / 10,372 |

Final images inspected: `renders/v4/transmission_g2/transmission_g2-iso.png`, `transmission_g2-reverse-iso.png`, and the matching two files under `renders/v4/transmission_g3/`, all within `.asset-image/transmission-2026-11-11/`. Both models are fully framed. The final oiled metal finish, restrained red covers, open guard mesh and distinct lubrication equipment preserve the approved family direction. Actual 6×6 m bounds and ±3 m docking faces are respected. G2/G3 use 14/18 surfaces respectively, within their registered budgets.

| Finding | Final status and evidence |
| --- | --- |
| TX-G01 exposed shaft spans | **Fixed.** Guards extend to standard docking fitting backs; actual torque cores continue through hollow class bands into coupling discs. Extent/axis tests pass; final front/reverse views inspected. |
| TX-A01 .8 m aisle and entry | **Fixed.** G3 north/south .8 m strips, real parked-open gates and open ends pass complete clear-volume, route, sole-support and control-reach checks. Ground-level strips need no raised-step fabrication. |
| TX-L01 usable low G2 fill | **Fixed.** Sealed low fill and hand-transfer pump connect to high reservoir; actual controls, reach and pump/discharge/tank joins pass. |
| TX-M01 G3 spindle/trip action | **Fixed.** Two coupling bays and central protected spindle are aligned; supported trip, bellcranks, pull rod and brake release form a connected path. Joint and clearance reports pass. |
| TX-M02 G2 barring axes | **Fixed.** Z-axis worm/crank drive is perpendicular to X-axis wheel, with a supported disengaged carriage. Rest-pose guard checks pass. |
| TX-G02 guard/hardware collisions | **Fixed.** Brake repositioned, G3 housing-cutout seams and local actuation slots provided, caliper support/foot cleared; actual mechanism-versus-guard probes pass. |
| TX-M03 connector core gap | **Fixed.** Shaft cores reach ±2.90 and meet the coupling discs; actual torque axial continuity passes. |
| TX-M04 trip fork/rotor conflict | **Fixed.** Stationary fork moved outboard of shaft and normal flyweight envelope; final fork guard-clearance test passes. |
| TX-L02 collection and vent topology | **Fixed.** Low pot and explicit scavenge pump serve the uphill transfer; supported perimeter vent avoids the former floor dip. Actual selected fluid endpoints pass. |
| TX-G03 pull rod through four end meshes | **Fixed.** Fitted passages at Y.78/Z−.66, inner radius .05, clear the .026 m rod. Exact final G3 saved-source probe finds no intersections with any guard mesh. |
| TX-G04 brake link through frame | **Fixed.** Upper frame is split at the existing actuation slot; exact final saved-source probe finds no release-link/guard intersection. |

Scope: source geometry, static engineering plausibility, actual access routes and selected mechanical clearances. The audits include all near meshes as access obstacles, actual bore/shaft geometry and supported control poses. They do not certify operating torque, rated braking, pressure, guard safety standards or a full moving simulation. Runtime preview/installation remain separate coordinator gates; this verdict does not claim those have completed. Historical checkpoint failures below are retained as evidence and are superseded by this final status table.


## Historical baseline — superseded by final v4 verdict

Owner-approved concepts establish the visual direction. Builder source has now been inspected at its first G2/G3 checkpoint; saved-source audit and renders are still pending, so no geometry approval is implied. The existing correction list is coherent and must be implemented in the editable model.

| ID | Severity | Evidence | Required correction / status |
| --- | --- | --- | --- |
| TX-G01 | Major | Both `concepts/transmission_g2-v1.png` and `transmission_g3-v1.png` expose shaft lengths between outer guards and docking couplings; G3 also exposes west brake/coupling regions. | Guard the rotating lengths continuously, leaving only docking faces accessible. Verify guard segments overlap at housing interfaces without colliding with the shaft. Pending geometry. |
| TX-A01 | Major | G3 concept image south yellow rail sits immediately against the machine; it does not demonstrate the promised .8 m clear aisle. Prompt requests north gate but reachable south instrument/control positions as well. | Provide a real supported .8 m walking strip, unobstructed gate/open-end entry and traversable step. Include toe boards, parked gate and control projections in clearance, and a continuous route to the south controls. Pending geometry. |
| TX-L01 | Major | G2 concept's prominent reservoir filler is above reach; the prompt proposes a low filling line to the elevated tank without naming a filling mechanism. | Make the actual fill reachable and physically useful: low sump/transfer-pump fill or another explicit upward filling method. A low gravity funnel connected to a high tank is insufficient. The high cap may remain an inspection cover. Pending source trace. |
| TX-M01 | Major | G3 concept does not visibly prove connected trip-to-brake actuation, separate coupling bays or protected telescopic spline. | Preserve specified aligned shaft stations and add actual supported bellcranks/pull rod terminating at trip latch and brake release. Keep the linkage out of the aisle. Pending geometry. |

## Checks actually performed

Read `design-review.md`, `concept-review.md`, both concept prompts, current `shaft_builder.py` G1 mechanism and reviewer protocol. Inspected both full concept PNGs. No numerical performance, safety rating or maintenance-life claim is inferred from those images.

Prepared `tools/blender/transmission_access_audit.py`: saved-source reopen; all near meshes included in body/head/foot checks; actual .8 m aisle volume and floor support; reachable actual controls; collinear torque extents; aligned genuinely open bearing bores; guard axial spans and selected mechanical/fluid joints. Independent per-model layout JSON will be populated from reviewed source coordinates before runs. Mesh aperture quality, lubrication topology, load paths and guarding completeness also require source and visual review; a passing extent test alone is insufficient.

Audit script currently frozen at SHA-256 `e6b35875fff8255f1a4258f62a78b350d59b4fe52b9d9701f262d78586ab8616`. No Blender run, export, builder edit, spec edit or paid image call was performed by this reviewer.

Keep the 6×6 m plot, straight axis Y1.05/Z0 and ±3 m docking faces; distinct long G2 three-bay flywheel hood versus compact G3 two-bay spindle hood; restrained power-industry paint; four grounded bearing stations; contained lubrication circuits and legible mechanical control linkages.

## First builder-source checkpoint — corrective work in progress

| ID | Severity | Source evidence in `tools/blender/transmission_builder.py` | Required correction / status |
| --- | --- | --- | --- |
| TX-M02 | Major | `g2_barring`: worm axis X parallel to line-shaft/wormwheel axis; crank shaft turns through Z without a gear transfer. | Make the worm/crank drive continuous and perpendicular to the wheel axis, with a plausible engaged swing position. Relayed. |
| TX-G02 | Major | G2 brake drum X1.45±.065 intersects internal guard end at X1.40 with radius-.13 aperture. G3 internal ends X±1.4 intersect bearing bodies/cap lugs/pedestals there; west caliper projects beyond stub mesh. | Move brake clear of seam or fit guard transition around actual mechanism. G3 needs housing-shaped clearance and a locally adequate brake guard, preserving aisle. Provide deliberate stationary linkage penetrations. Relayed. |
| TX-M03 | Major | `g2_drivetrain`/`g3_drivetrain` stop core shafts at `port_back`; kit half-coupling disc reaches only .10 m inboard while the intervening .06 m class band is hollow. | Continue actual core shaft through the class band to the disc inboard face ±2.90. Docking faces unchanged. Relayed. |
| TX-M04 | Major | G3 `Trip_latch_fork` at (2.08,1.05,-.17), size(.09,.07,.27), reaches Z−.035 and penetrates the .08-radius shaft. | Move stationary fork clear of shaft/hub and use a mechanically distinct working pickup/collar. Relayed. |
| TX-L02 | Major | G3 collection line falls to Y.025 then climbs to receiver Y.61, above west manifold Y.57; vent header also dips to floor then rises. | Low collection pot and explicit scavenge/transfer stage for the uphill leg; supported high perimeter vent without a condensate-blocking dip. Parent confirms authoritative brief updated for this correction. |

The separate per-model audit layout JSONs now contain independently selected approach routes, full .8 m clear aisle volumes, actual control prefixes, shaft/bore selectors, flywheel lower relief, and lubrication/trip link joints. No Blender run has been performed by this reviewer. G2 low hand-transfer pump resolves TX-L01 in the source design; final contact/reach still requires saved-mesh evidence. Both G3 gates and open ends are physically modeled in source, pending actual clearance verification.

## G3 v2 saved-source checkpoint

Source `builds/transmission_g3-v2/transmission_g3.blend` passes 398/398 independent audit checks, including actual aisle volumes/routes, reachable controls, open aligned bores, shaft continuity and selected lubrication/linkage joins. Inspected `renders/v2/transmission_g3/transmission_g3-iso.png`; frame crop and material-coverage gate remain known coordinator issues. This is not final approval.

**TX-G03 — major, not fixed at v2:** saved-source triangle BVH probe confirms `Trip_pull_rod` intersects the four `Guard_G3_01_end_mesh{,.001}` / `Guard_G3_03_end_mesh{,.001}` panels. Provide fitted clearance passages at Y.78/Z−.66 for the .026 m pull rod and its axial stroke. Preserve the connected linkage and aisle. Exact source hash and result saved in `g3-v2-pair-probe.json`.

The same targeted probe confirms no guard intersections for the corrected `Trip_latch_fork`, `Trip_station_foot` and `Brake_caliper_support`. Low scavenge pot/pump and raised vent route are now present; exact saved mesh connection tests pass. The geometry audit is supplemental to visual and topology review and did not contain the new rod-versus-panel pair test; its passing result does not close TX-G03.

## V3 saved-source and render checkpoint

G2 geometry is ready for owner review at this checkpoint: `builds/transmission_g2-v3/transmission_g2.blend`, SHA-256 `5853ac26227ea20002f582bf9e89d026ff07e396c9c8857c3152d24c47b1d0d1`, 154/154 access/mechanism checks plus 7/7 targeted guard/bed checks pass. Inspected both `renders/v3/transmission_g2/transmission_g2-{iso,reverse-iso}.png`, which now frame the complete asset. No remaining major G2 geometry issue identified. Final source/provenance may be refreshed with the shared builder's G3 correction.

G3 still needs the bounded guard correction. Inspected `renders/v3/transmission_g3/transmission_g3-reverse-iso.png`. Targeted reopened v3 source SHA-256 `b2e9c33ccd432444a605a163f351009e7d193adf96209b815c0e485ab653284c` confirms TX-G03 remains and adds **TX-G04 — major:** `Brake_release_link` overlaps `Guard_G3_00_north_frame.001`. The mesh slot exists, but the continuous upper frame rail crosses it. Split that rail locally over the existing slot X[-1.94,-1.76], retaining framed ends, rather than relocating the linkage.

Reusable read-only probe: `.asset-image/transmission-2026-11-11/guard-mechanism-probe.py`, SHA-256 `4d2c385a1d366b4def3c5e85a9d456a274ac561ccda1293105ae30b310cab87c`. Run with `--blend`, `--kind`, `--out`; outputs actual saved-source hash and every tested pair category. Both v3 reports are alongside their sources as `guard-mechanism-probe.json`. G3 passes the other six categories (fork, station foot, caliper support, pickup lever, reset stem, manual release). Audit tooling under `tools/blender/` was not changed.
