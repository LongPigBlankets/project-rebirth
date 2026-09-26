# Shared pipeline fixes: verification

Verified on 2026-09-19 with Blender 5.2.0 LTS and Godot 4.6.2, using isolated project copies. No production assets were promoted.

| Check | Result |
|---|---|
| Offline pipeline/contract/provenance/promotion suites | 60 tests passed |
| Blender enforcement suite | 12 tests passed, including full pipe/conveyor/chute banks, moving retort slot, midpoint bounds and collision rejection |
| Candidate spec validator | 0 errors; 60 existing migration warnings |
| Runtime contract parity and mount tests | 22 checks, 0 failures |
| Schema / catalog / port heights | 1,286 / 657 / 288 checks, 0 failures |
| Power / retort / workshop assets | 578 / 55 / 149 checks, 0 failures |
| Industry simulation | 519 checks, 0 failures |
| Generated catalog routes, with all three fixture factories installed only in a temporary copy | 35 checks, 0 failures |
| Fresh Blender source reopen | Passed for banked host, workshop attachment, retort slot and existing `burner_g2` |
| Final Godot preview of those four models | Passed; 7,591 candidate checks, 22 contract checks, 9 legibility checks |
| Phase evidence | 75 phase captures, plus ordinary views, masks and lineups; 99 PNGs in total |
| Generated brief pages/index | Regenerated all 123 briefs; cleanroom packet confirms 6×6 |
| Patch whitespace | `git diff --check` passed |

The synthetic fixture families deliberately use report-only art/legibility checks; they exercise plumbing and motion contracts, not production art direction. `burner_g2` retains its explicit historical legibility exception and passed strict material/coverage checks. Its unstaged process-chamber lineup neighbour produced the expected warning; this was a compatibility preview, not a complete ladder approval.

The final preview measured 8.315 ms p95 frame interval and 40 visible/hidden draw-call delta for `burner_g2` on Apple M5 Pro, Godot's Compatibility renderer, 1600×900. These are a paused strategy-view scene observation, include vsync and other scene work, and have `budget_status: measured_only`. They do not establish a batch-wide performance budget.

Current local evidence is in `/private/tmp/rebirth-contract-preview-final/` (report, captures and sheet), with builds under `/private/tmp/rebirth-shared-fixture/.asset-image/builds/*-v3/`. The pipeline records these automatically for future production runs. The saved burner source reopened with 225/160/107 editable objects across its LODs and 15 packed images.

One existing brief-design issue remains visible: `component_briefs.py validate` reports steam emitted at 3.08 m without a consumer at that tier. This implementation does not change that engineering decision or invent a compatible consumer. Generic motion checks remain sampled, mounting clearances remain authored envelopes, and linear routing/attachment gameplay integration remain outside these shared asset contracts. See [the contract reference](shared-contracts.md) for those boundaries.
