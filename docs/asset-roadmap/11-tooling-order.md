# 11. Tooling order: what to build first so every new module comes out with the right colours, colour coverage, ports and TL

**Decision.** Build the **style-token file and the spec validator first**, then put the enforcement where every new module already passes through, `export_candidate()` in `tools/blender/candidate_kit.py`, and only then the game-side consumers, the ladder and legibility checks, and the promotion tool. Colours, coverage, ports and technology level are four views of one table; until that table exists as data, each of the ten assessments adds checks that have nothing to read. This reorders the earlier "first ten actions": packaging the builder library, texture consolidation and the animation driver move behind the token-and-enforcement track, because none of them is needed to make the next module correct, and all of them are easier once the tokens exist.

## 11.1 Why this order (from rereading documents 01–10)

Every document's own order of work starts from the same two dependencies:

- Documents 02, 03, 04, 07 and 08 all begin with or assume `style_tokens.json` (industry paint, TL rows, material library, port classes, weather response) and spec fields (`ladder`, `grade`, `tech_level`, `industry`, `tall_elements`, `enclosable`). Documents 05 and 06 reuse the port classes and height tiers. Documents 09 and 10 need the material library as data before the surface shader or the looks can be tuned against it.
- The only place a new module is forced through today is `export_candidate()`: all seven modern family builders `exec` the kit as a whole file, it already refuses to export on marker, bounds, pivot and budget failures (`tools/blender/candidate_kit.py:348-413`), and `tests/candidate_asset_test.gd` repeats those checks in Godot. The older per-building builders and their `exec` chain are not on the path of any new module, which is why packaging them is not a prerequisite.

What is missing for the four things the owner named:

| Concern | Today | Gap |
| --- | --- | --- |
| Colours | paint multipliers in `scripts/building_finish.gd:17-22`, accent literals in `candidate_kit.py:56-70`, base materials in `steel_builder.py:18-23`, a hand kind→industry table that defaults to metallurgy | no single source; spec says `category`, code says `industry`; Assembly bakes its paint and ignores the runtime tint |
| Colour coverage | a prose rule: accents 3–8 % of visible surface, paint "the frame and a few panels, not every surface", red rare | never measured; reviewers eyeball captures |
| Ports | catalog ports with heights, `Port_<id>` markers checked in four rotations | fittings are class-neutral and direction-free; pad colours live in `scripts/industrial_view.gd:5`; nothing checks the front of a port is clear |
| TL | `tech_level` in every candidate spec, the grade language in an ignored folder | read by nothing; no rule connects a TL to allowed materials and accents |

## 11.2 The order

Effort: S = under a day of agent work, M = one to three days, L = more. "Fails" is what stops a build or a test.

| # | Tool | What it is | Enforces | Needs | Effort |
| --- | --- | --- | --- | --- | --- |
| 0 | **Housekeeping** | Commit the main checkout's builders and specs (burner, generator, lance, process-chamber; dam entries); move `BRIEF`, `BUILD`, `REVIEWER`, `GRADE-LANGUAGE`, `OWNER-FEEDBACK` and the design records into `docs/asset-workflow/candidates/` | the tree builds; the rules are in git | — | S |
| 1 | **`data/catalog/style_tokens.json`** + loaders | One file: industries (paint, luminance band, **paint share range**), tech levels (allowed base materials, required and allowed accents, **accent share range**, forbidden materials), shared material library, port classes (colour, fitting, aperture, height tier), legibility thresholds. `tools/blender/tokens.py` and a `StyleTokens` loader in Godot. Seeded from current values so nothing changes visually (template: `templates/style-tokens.example.json`) | nothing yet; it is the table everything else reads | 0 | S |
| 2 | **Spec v2 + `tools/validate_specs.py` + `data/catalog/ladders.json`** | Spec fields `ladder`, `grade`, `tech_level`, `industry` (renamed from `category`), `tall_elements`, `enclosable`; validator run by `asset-build` before Blender starts | unknown industry or TL; port class not in tokens; port height not on the class tier; rung contract differs from its ladder without a declared `contract_delta`; TL decreasing along a ladder; missing builder file | 1 | M |
| 3 | **Kit enforcement A: materials and TL** | `candidate_kit.py` takes every material from the tokens by shared name (the per-family rename table goes); `export_candidate` records the material set in `_metrics.json` | a material or accent not allowed at the spec's TL (stainless at TL2, brass at TL4); a required accent missing (safety yellow at TL4, LED at TL5); a literal colour not in the tokens | 1, 2 | M |
| 4 | **Kit enforcement B: `port_fitting()`** | One kit function emits the class fitting at each port: class archetype, class-coloured band, male spigot for out / recessed socket for in / plain coupling for two-way, chevron plate; dimensions from the tokens; named `PortFitting_<id>_in/out/two` | a port without a fitting; fitting class or direction differs from the spec; geometry inside the port's clearance box; a yellow accent within 1 m of a port | 1, 2 | M |
| 5 | **Kit enforcement C: coverage measurement** | `review_render.py --coverage`: an ID pass from the sw, ne and strategy cameras with every material replaced by a flat colour per token class (industry paint, each accent, base families, emissive, port band); pixel counts per class written to `_metrics.json` under `coverage` | paint share outside the industry's range; accent share outside the TL's range; red above its cap; port band under its minimum in the selected view | 1, 3, 4 | M |
| 6 | **Game-side consumers** | `building_finish.gd` reads paint and industry from tokens and the building's `industry` field (the hand table goes; Assembly's baked paint becomes the runtime tint); `industrial_view.COLORS` reads `tokens.ports`; `tests/candidate_asset_test.gd` checks fitting nodes against the catalog kind and class, the material set against the TL row, and the coverage numbers against the token ranges | the same rules a second time, on the imported model, so a hand-edited GLB cannot pass | 1–5 | M |
| 7 | **Ladder and legibility checks in the preview** | `tests/ladder_test.gd` and `asset-preview --ladder` (contract equality, TL monotonic, hero and tall-element growth, accent count, silhouette difference); `tests/legibility_test.gd` on the strategy capture (body luminance band, industry hue pixels, accent pixels, pairwise ΔE in the lineup, deuteranopia pass) | a rung that is a re-dressed copy; a module whose paint or accents vanish at the strategy camera | 2, 6 | M |
| 8 | **`tools/asset-promote`** | One command: catalog entry from the spec (ports, ladder, grade, TL, industry), files installed, factory route, `--import`, the route's tests plus 6 and 7, per-asset doc from the design | a promotion that skips a check or forgets a field | 2–7 | M |
| 9 | Next tracks, in parallel once 2 exists | Animation (`phase_state`, `module_pose_model.gd`, `--phases`; document 01) · builder library package and texture consolidation (documents 03, 04) · surface shader, weather and looks (documents 07, 10) · linear kit (document 05) | — | 2 | L each |

## 11.3 What each of the four concerns gets, and when

- **Colours** are correct by construction after step 3 (a builder can only ask for a token material) and verified in game after step 6.
- **Colour coverage** is measured from step 5. The ranges to seed in the tokens: industry paint 8–25 % of visible pixels at TL4–TL5 and 0–10 % below (ladders start with brick); accents 3–8 % from TL3 up; red ≤ 1 % unless the spec declares a TL4 pressure vessel; port bands ≥ 1 % in the selected near view. These come from the grade language and the owner's "paint must not swamp" ruling; the legibility test in step 7 checks the same thing on a real capture, because tint and lighting change what the player sees.
- **Ports** are correct in data after step 2 (class, tier, contract) and on the model after step 4 (fitting, direction, clearance); the pads in game read the same colours after step 6.
- **TL** is validated in data after step 2 (exists, monotonic per ladder), enforced on materials and accents after step 3, and visible in the ladder sheet after step 7.

## 11.4 First two weeks, concretely

1. Step 0 and step 1 together: no visual change, one commit each; the token file is seeded by script from the current literals so the diff is reviewable.
2. Step 2 next, with the existing 21 committed specs (and the 13 uncommitted ones) migrated by the validator's own `--fix` for the field rename; `ladders.json` written for the nine ladders that already have rungs (burner, process chamber, retort, compressor, generator, steam, hydro, rolling mill, drawing & extrusion, assembly, lance).
3. Steps 3 and 4 in parallel (different parts of the kit); rebuild one family end to end as the proof (burners: four rungs, TL2–TL5, heat, gas, air and exhaust ports) and compare its sheets before and after.
4. Step 5, then rebuild the same family and tune the coverage ranges against what the owner already approved; only then apply to the other families.
5. Steps 6–8. After step 8 the promotion of the P1 backlog (document 04 §4.6) is mechanical.

## 11.5 What moves later, and why that is safe

- **Builder library package**: the `exec` chain only matters to the legacy builders; every new check lands in `candidate_kit.py`, which family builders load whole. Package it when the kit grows past one file, which steps 3–5 will cause; doing it after them means packaging the final shape once.
- **Texture consolidation**: a repository-size and import-time fix; it does not change whether a new module is correct. It becomes easy after step 3, when materials are referenced by shared name.
- **Animation driver and phase sheets**: independent of colours, coverage, ports and TL; they need spec v2 (step 2) for the `animation` block and can start then.
- **Surface shader, weather, looks, renderer**: all read the material library; they should start after step 3 so that they bind to token names rather than to today's per-family names.
