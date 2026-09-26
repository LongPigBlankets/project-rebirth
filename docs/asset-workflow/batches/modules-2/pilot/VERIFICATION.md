# Pilot preparation verification — 2026-09-19

Ready to dispatch three Sol / Extra High workers for the articulated-geometry gate. No pilot asset production or agent launch occurred during preparation.

- `tools/asset-pilot preflight`: ready, no errors; 11 assets; Blender 5.2.0 LTS and Godot 4.6.2 pinned with the external kit and 384 shared input hashes.
- All 11 `asset-build` routes: dry runs passed. Builder scaffolds deliberately raise `PILOT_NOT_AUTHORED` on actual geometry builds until their worker implements them. A registered route is not a completed asset.
- Offline suite: 67 tests passed (`test_asset_pilot`, `test_asset_contracts`, `test_asset_build`, `test_asset_preview`, `test_asset_promote`, `test_validate_specs`, `test_style_tokens`). Includes real cross-process host locking, transitive builder provenance, changed artifact/capture rejection, shared usage attribution, failed/missing gallery cells and fixed row framing.
- Godot `schema_test.gd`: 1,290 checks, zero failures. The host printed its existing macOS certificate lookup diagnostic after the successful test result.
- Spec validation: zero errors, 71 warnings. Sixty are from the existing batch; 11 pilot candidates still lack numeric `tall_elements` metadata. Their briefs retain the authoritative tall-element descriptions. Workers report exact authored locations for coordinator review before later roof/cutout integration; all pilot candidates are currently non-enclosable. No strict acceptance limit was relaxed.
- Blender isometric smoke render: existing `contract_host` test GLB imported and rendered successfully at 640×640, fixed orthographic scale, SW direction (-1,-1,+1). Image inspected. This was fixture geometry, not a pilot deliverable.
- Browser review: three rows with 3/4/4 cards; equal top positions within each row, horizontal overflow for rows wider than the viewport. All 11 cells clearly say pending production, with working animation explicitly unvalidated.
- `git diff --check`: clean.

The gallery contains pending slots, not fabricated renders. Final production renders, `.blend`/GLB validation, full-ladder visual review, runtime measurements and actual provider usage are worker/reviewer deliverables. Usage import is supported; provider telemetry is not automatically collected. Unknown counters remain unknown.

The earlier shared contract implementation and its Blender/Godot verification are recorded in `docs/asset-workflow/shared-fixes-verification.md` and commit `3ed2186`. This preparation extends it with bounded instructions, registrations, scoped packets, a pinned preflight, job serialization, independent-family provenance and the HTML/Markdown isometric gallery workflow. The launch coordinator creates worktrees from the preparation commit and records that revision before dispatch.
