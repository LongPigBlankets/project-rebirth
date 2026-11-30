# Liquid Reactor G1 — independent build review

Verdict: **ready for owner review** — v9. Open findings: 0 critical, 0 major, 0 minor.

Reviewed scope: owner-approved four-column TL5+ design, 14 × 20m footprint, shared top platform and corrected exterior stairs. This is readiness to show Blender renders, not approval to install.

## Findings and re-review status

All previously raised findings are fixed. Evidence paths below are relative to the repository.

| ID | Earlier severity | Status | Evidence of correction |
|---|---|---|---|
| L01 | major | fixed | Saved v9 top deck has east stairwell opening and guarded sides. All 128 sampled walking volumes pass; final reverse render shows a clear upper arrival. |
| L02 | critical | fixed | Separate pair-local interstage risers and low connecting lanes; v9 saved circular sweep paths have no unintended tube-to-tube contacts. Deliberate tees and shared relief routes are excluded. |
| L03 | major | fixed | Oil and effluent exchanger routes now approach their nozzle tips along the correct axis with a straight spool. |
| L04 | major | fixed | West feeds clear heater/cabinet bodies, heat receiver and support hardware. Gas feed rises over the heat sleeve; northern cross-run clears footings. |
| L05 | critical | fixed | Both exchanger sides connect, deliberate feed mixing is identifiable, and knock-out drainage joins sour-water recovery. |
| L06 | critical | fixed | Recycle header now uses X3.2 outside the east vessels before turning into the between-row riser; no reactor-shell penetration in v9. |
| L07 | major | fixed | Cooler return passes below core; hot vapour line clears flue; exchanger return rises above the level bridle after leaving the rack. No unintended pipe/equipment mesh contacts remain in the checked routes. |
| L08 | major | fixed | Individual separator leg feet leave drains/recovery open. Sour-water lane clears the rack feet, and north feed runs clear tower bases. |
| L09 | major | fixed | Instrument clusters shifted clear of risers; rear maintenance blanks moved to rear faces; effluent clears stair entrance posts; cable/pipe support posts and upper rails clear the tubes. |

## Checks performed

- Read `docs/asset-workflow/batches/modules-1/REVIEWER.md`, `docs/asset-workflow/style.md`, `build/design.json`, `tools/candidates/liquid_reactors.json`, builder source and relevant shared geometry/contract helpers.
- Inspected approved concept `.asset-image/liquid-reactor-2026-11-16/concepts/liquid_reactor_g1-tl5plus-14x20-v1.png`; studio v5 front/reverse/stairs/process-detail; v8 front/reverse; and final `.asset-image/liquid-reactor-2026-11-16/renders/v9/liquid_reactor_g1-front.png` and `liquid_reactor_g1-reverse.png`.
- Independently reopened `.asset-image/liquid-reactor-2026-11-16/builds/v9/liquid_reactor_g1.blend` in background Blender for mesh checks. Near editable assembly contains 4,786 meshes.
- Four flights: sixteen risers each, 0.175m rise, 0.3625/0.4031m going, 25.77°/23.47° pitch, 1.2m nominal width. Four connecting corner landings and a shared deck around all four vessel openings.
- Tested 128 sampled body volumes across all flights, four landings and principal top-deck paths. Flight clearance width 0.8m; body extends 0.08–2.05m above each tread. **Zero intersections**. This is a sampled clearance check, not a human-navigation simulation.
- Compared actual saved route sweep segments for unintended process-circuit contacts, then intersected pipe meshes against equipment/structure meshes. **No unintended tube-to-tube or tube-to-equipment/structure intersections** after classifying intended tees, mating nozzles, inline valve bodies and support contacts. This does not claim an exhaustive audit of every bolt, flange or instrument wire against every other small part.
- Evidence under `.asset-image/batches/modules-1/liquid_reactor_g1/reviewer-scratch/`: `v9-access-mesh.json`, `v9-pipe-mesh.json`, `v9-sweep-audit.log`, `saved-layout-proximity.json`; earlier failing audits retained for traceability.
- Shared contract validation returned no errors for seven expanded endpoints: west heat inlet; north oil/process gas/hydrogen; south distillate/sour water/purge. V9 saved metrics retain these seven fittings and the 7 × 10 tile footprint.
- V9 metrics: 214,700 / 106,676 / 45,156 triangles against 300,000 / 170,000 / 75,000 limits; 14 / 13 / 13 surfaces against 18. Height 13.097m against 13.4m. Source reopen check passed; 27 packed images. Style and coverage report problem lists are empty.
- Parent reports all 295 final v9 runtime checks passed and visually inspected the final Godot review sheet without a blocker. This reviewer did not rerun Godot or independently inspect those runtime captures.

## Bounded limitations

- Full exchanger tube-bundle withdrawal space is not demonstrated; routine cover access and operating circulation are represented. Do not claim full maintenance-removal clearance.
- No pressure-vessel, pipe-stress, thermal-expansion or statutory engineering certification is implied by the visual asset review.
- Far-LOD gameplay readability and final terrain contrast are covered by the parent's runtime review, not the independent Blender mesh audit.

## Keep

Four distinct green-capped columns and shared dark top deck; connected exterior stairs with yellow accents; silver cladding seams, sensor cassettes, instruments and flange detail; low exchanger/cooler/compressor bays; separated process routes and grounded supports.

## V10 addendum — dark metal anti-slip floor

Verdict: **ready for owner review**. No new critical, major or minor findings in this limited revision.

- Inspected `renders/v10/liquid_reactor_g1-front.png` and `renders/v10/liquid_reactor_g1-reverse.png` under `.asset-image/liquid-reactor-2026-11-16/`. Gunmetal panels replace the broad white base, read distinctly from the silver equipment, and retain visible seams, yellow aisle marks and perimeter drain grates. Fine tread detail is subtle at this full-asset framing, appropriately subordinate to the machinery.
- Read the revised `slab()` implementation: 70 panels; near-LOD diamond tread rises 4mm from panel top, below aisle markings and the entry landing. Flush fasteners and clear margins around seams avoid prominent floating or obstructive details. Medium/far LODs omit tiny tread while retaining panels.
- V10 and v9 saved `engineering-layout.json` files are exactly equal. No whole-plant clearance audit was repeated for this floor-only change; the previous bounded engineering findings remain closed.
- V10 source reopen check passed. Recorded triangle counts 250,776 / 107,312 / 45,996 and surface counts 15 / 14 / 14 remain within unchanged budgets. Bounds remain unchanged. Final Godot validation is the parent's responsibility.
