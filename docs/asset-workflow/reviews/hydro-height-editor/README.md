# Adjustable dam connections — review editor

[Open the interactive editor](http://127.0.0.1:8732/height-editor/).

Owner-confirmed scope: interactive review editor and contracts first; game integration with simulation. This is a schematic of the connection assembly. It does not change the game, installed GLBs, reservoir levels or power.

Both inlet and outlet adjust in 0.5 m steps, measured from the same stored dam-local bed datum. Grade ranges are G1 1–2 m, G2 1–5 m and G3 1–10 m. Following the owner's final rule, **output must be strictly lower than input** to save; equal heights are rejected. The smallest valid separation is therefore 0.5 m. The 1 m minimum still appears on both controls, even though an inlet at 1 m cannot form a valid pair with an outlet in this range.

The controls permit temporary invalid drafts in either editing order. Preview geometry moves immediately, while dashed marks retain the last saved positions. Save validates the pair again and commits both values together. Cancel restores the saved pair. The prototype stores valid settings in this browser and reloads them; it never writes a game save. Higher grades preserve existing settings and unlock larger maxima. Previewing a lower grade rejects incompatible saved heights instead of silently clamping them.

The diagram moves openings, collars and supporting clamps, and redraws continuous pipe risers and rounded bends to a fixed 1.05 m turbine connection. Invalid geometry is highlighted. The dam crest, foundation and mechanical shaft are not moved. The shaded wall is a grade envelope, not a raised reservoir. Pipe widths and fittings are schematic, so this does not establish full-size clearance or hydraulic viability. The machine symbol is a common connector reference, not new G1 wheel geometry.

The [authoritative contract](../../briefs/hydro/adjustable-heights.json) specifies the future 3D attachment groups, unchanged bore sizes, collision/port endpoint alignment, site checks, atomic updates, rotation, save/load and grade-upgrade invariants. Game integration must check real submergence and routes, not treat connection drop as net head or move water to a user-selected height. Mountain Dam needs its own height-range contract.

## Verification

- Exhaustive policy test: all 451 supported pairs across three grades, checking strict inequality, atomic commit and persistence round-trip for valid pairs.
- Invalid values: nonfinite, malformed, unknown grades, out-of-range and off-step values; invalid save records preserve the valid fallback.
- Grade compatibility: every valid lower-grade pair remains valid after upgrading.
- Browser checks: equality and reversed drafts disable Save; correcting a draft enables it; Cancel restores both values; saved 4.5/2 m persists across reload; G2→G3 retains it; G3 10/9.5 m is valid, 10/10 m is not; an incompatible downgrade is rejected; G1 1.5/1 m works through a step button.
- Visually reviewed the moving geometry at G1 minimum separation and G3 upper range. Browser layout and contract loading work in the existing review server.

Run from the worktree root:

```sh
node docs/asset-workflow/reviews/hydro-height-editor/height-state.test.mjs
python3 -m unittest discover -s tools -p test_hydro_upgrade_contract.py
python3 docs/asset-workflow/reviews/hydro-g3-kaplan/package_review.py
```

Packaging copies the editor and contract into the existing review-only server directory. No new server root or external dependency is needed. This is self-review by the builder, not an independent review.
