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

## 11.6 Status (2026-09-18)

Steps 1–8 are in the tree (8 as a first version); the burner ladder is the proof family and is strict.

| Step | State | Where |
| --- | --- | --- |
| 1 Tokens and loaders | done | `data/catalog/style_tokens.json`, `tools/blender/tokens.py`, `scripts/style_tokens.gd`, `tests/style_tokens_test.gd`, `tools/test_style_tokens.py` |
| 2 Spec v2, validator, ladders | done | `tools/validate_specs.py` (run by `asset-build`), `data/catalog/ladders.json` (11 ladders), 41 specs migrated, `tools/test_validate_specs.py` |
| 3 Materials and TL | done | `candidate_kit.py` (`_apply_token`, `paint`, `glow`, `_check_style`), `style` block in the metrics |
| 4 `port_fitting()` | done | `candidate_kit.py` (`port_fitting`, `port_back`, `fitting_depth`, `_check_fittings`), `port_fittings` block in the metrics |
| 5 Coverage | done | `review_render.py --coverage`, run by `asset-build`; `coverage` block in the metrics |
| 6 Game-side consumers | done except Assembly | `building_finish.gd` and `industrial_view.gd` read the tokens, 23 catalog rows carry `industry`, `candidate_asset_test.gd` repeats the style checks. Assembly still bakes its paint in `shop_builder.py` |
| 7 Ladder and legibility checks | done | `tests/ladder_test.gd`, `tests/legibility_test.gd`, building masks in `tests/asset_preview_capture.gd`, `tools/asset-preview --ladder` |
| 8 `asset-promote` | first version | `tools/asset-promote`, `tools/test_asset_promote.py`. Installs a previewed, clean build and writes the spec's identity fields into an existing catalog entry; needs `--approved`; restores on a failing import or test. It installs no `.blend` (none is committed) and rewrites only catalog fields that differ. It does not create catalog entries, add factory routes or write the per-asset document: those stay manual |

What differs from the plan above, and why:

- **The rename table moved into the tokens instead of disappearing.** The installed GLBs and the three factories bind maps by `Power_*`, `Retort_*` and `Workshop_*` names. Each token lists those names under `factory_names`, the kit and the game resolve either spelling to the token, and nothing installed had to be rebuilt. Texture consolidation (document 03 section 3.7) can drop the per-factory names later.
- **Enforcement is strict by default; a family opts out** with `"style_enforcement": "report"`, because the 37 other candidates were built before the rules existed. Report mode records the same problems without refusing the build, and the validator warns about every family still in it.
- **Changed 2026-12-23:** the four new plants are the finish standard (`finish_standard` in the tokens). TL4 paint share is now 2–25 %, the brightness ceiling 0.72 and the emissive-only threshold 0.9; forest green is no longer the target for chemistry.
- **Owner ruling, 2026-09-18 (evening): paint share is 8–25 %.** TL3 allows 0–25 %, TL4 and TL5 8–25 %. Large shells are two-toned, and the paint goes on top because that is what the strategy camera sees: industry paint above the waist (upper casing and roof), a plain dark or grey plate below. `burner_builder.py` splits the G2–G4 casing just above mid-height (`oct_half`, `WAIST`); the heat duct, the G3 windbox and the G4 skid bases below the line are plain. Rebuilt strict, the ladder measures paint 0 / 23 / 22 / 16 % and its preview passes (610 / 9 / 24 checks). Capture: `benchmarks/burner-two-tone-2026-09-18.jpg`. The installed burner GLBs are still the single-tone builds until the owner approves a promotion. The paragraph below is the history.
- **Coverage ranges were tuned on the burners**, as 11.4 step 4 asks. Measured paint share for G1–G4 is 0 / 45 / 38 / 30 % and accent share 0.5 / 3.8 / 9.8 / 9.2 %; the proposed 8–25 % paint range would have refused all three painted rungs, so the ranges are TL3 0–50 %, TL4 8–45 %, TL5 8–40 %, accents 3–12 % at TL4–TL5. Whether 45 % blue shell is "paint swamping" is an owner decision; the numbers are now there to make it with.
- **Port colours are today's pad colours**, with the respaced palette of document 08 kept as `proposed_color` until the owner decides (8.7).
- **Air and exhaust fittings are sized to the built pipes** (0.18 m and 0.21 m radius), not the 0.30 m of the template.
- **Vertex colours.** Blender 5.2's glTF exporter writes real vertex colours for one primitive per multi-material mesh. The kit gives that slot to the port band; the `Weathering` tint, which only ever reached the first surface, is no longer exported from candidate builds.

### Report-mode survey of the other families (all 41 candidates rebuilt, 2026-09-18)

Every candidate builds. The four burners are clean; the other 37 list what their migration has to fix (`style.problems` and `coverage.problems` in each `_metrics.json`):

| Finding | Count | Meaning |
| --- | --- | --- |
| Builder geometry in front of a fitting | 53 ports | the builder's own collar or pipe end covers the kit fitting: remove it and end the run at `port_back()` |
| Port bands under 1 % | 27 models | mostly follows from the row above (covered fittings) and from electricity-only or single-port modules |
| Accent share outside the TL range | 24 models | to be judged per family once the ranges are agreed |
| Paint share outside the TL range | 15 models | the same; Assembly bakes its paint and reads as 0 % |
| Safety yellow within 1 m of a port | 7 ports | move or repaint the part |
| Required accent missing | 19 models | TL4 without safety yellow (7, five of them the dams), TL5 without LED teal (5), TL2 without brass (4), TL3 without cable black (3): add the accent or an `accent_waivers` entry |
| Material outside its TL | 5 | glass at TL4, stack-light beacons and a computer at TL3, brass at TL5 |
| Literal colours | 5 materials | `steam_engine_builder.py` redefines brass; `hydro_builder.py` makes `Power_Lamp` with `mat()` |
| Over budget with fittings | 2 LODs | disappears when the old collars go |

### First ladder and legibility readings (burner ladder, game captures, balanced look, 09:00)

`tools/asset-preview burner_g1 --ladder --staging … --also burner_g2=… --also burner_g3=… --also burner_g4=…` passes: candidate test 570 checks, legibility 9, ladder 24.

| Rung | Body luminance (strategy) | Ground | Gap (min 0.10) | Metallurgy-hue pixels | Silhouette change from the rung below |
| --- | --- | --- | --- | --- | --- |
| G1 | 0.23 | 0.30 | 0.07 | 0 % (brick, no paint) | — |
| G2 | 0.26 | 0.30 | 0.04 | 47 % | 47 % |
| G3 | 0.29 | 0.29 | 0.01 | 38 % | 43 % |
| G4 | 0.41 | 0.30 | 0.11 | 25 % | 44 % |

- G1–G3 sit within 0.10 of the meadow's luminance, which is the "dark cluster on green" of document 03 in numbers. Legibility thresholds are proposals, so they warn unless a family file sets `"legibility_enforcement": "strict"`; burners do not.
- Mean-colour difference inside the ladder is below the ΔE 12 target for G1/G3 (9.8) and G2/G3 (9.4).
- The three-cue rule: G1→G2 and G2→G3 change era and accent count; G3→G4 changes only the era (hero height 3.78 → 3.51 m, four accents on both). No burner step grows the hero by 25 %; G1 is the tallest rung because of its brick stack.
- Display names do not follow `<Ladder> G<n> · <Type name>` yet (warning).
- Industry paints on the shell map (normal / deuteranopia ΔE, luminance gap): metallurgy–chemistry 7.3 / 4.8 / 0.01 is far under the 25 and 0.08 targets; chemistry–power 23.9 / 18.7; manufacturing–power 26.7 / 19.8. Manufacturing measures 0.40 luminance against its 0.55–0.65 band and chemistry 0.32 against 0.42–0.52. This is the measurement document 03 section 3.4 asks for before the paint trials are decided.

### Evening of 2026-09-18: owner rulings applied

- Paint share 8–25 %, burners two-toned with the paint on top (above).
- The shell colour map is neutral grey; industries carry `paint_color`; chemistry is forest green (ΔE 45 from metallurgy, 33 under deuteranopia; against power's dark red it is 18 under deuteranopia, separated by lightness instead). Capture: `benchmarks/industry-paint-2026-09-18.jpg`.
- Textures are stored once: `tools/dedupe_textures.py`, applied by `asset-promote` on install (models 264 → 61 MB, extracted pictures 217 → 26 MB). See `docs/asset-workflow/blender.md`.
- Research and cost rules for generated catalog entries: `docs/asset-workflow/promotion-rules.md`.
- `tools/asset-promote --new` uses them: it generates a provisional prototype entry, routes the module by data (`scripts/module_routes.gd`: factory, model path, click-box height, prototype status and inspector text, so no game script is edited per module) and writes `docs/modules/<id>.md`. Power and retort factories only; the workshop factory has no route yet. Rehearsed end to end in a throwaway checkout where Burner G2 had never been installed: import, token, schema, catalog, port-height and `tests/generated_modules_test.gd` suites pass, and a failing test rolls everything back. Quantities are flat placeholders by owner ruling.
- The two-tone burners are promoted (G1 unchanged byte for byte; G2–G4 replaced).

### Promotion state (2026-09-18)

Burner G1–G4 were promoted with `tools/asset-promote` from the rebuilt, strict builds (kit port fittings, end-wall and windbox-inlet fixes); their catalog entries now carry `ladder`, `grade` and `tech_level`.

| Group | Candidates | State | What promotion needs |
| --- | --- | --- | --- |
| Installed, same geometry as the builder | `injection_lance`, `electric_injection_lance`, `process_chamber_g2`–`g4`, `brick_retort`, `alloy_retort` (7) | in the catalog, the factory and `assets/`; built before the kit fittings | migrate the builder (own port collars out, runs end at `port_back()`), clear the 1–6 reported style problems each, set the family strict, preview with `--ladder`, promote |
| Never installed | compressors G1–G4, rolling mill G1–G3, drawing & extrusion G1–G3, generators G2–G4, hydro turbine, high-power hydro turbine, five dams, machine works, assembly G1–G4, steam engine, steam turbine, supercritical turbine, two sCO₂ turbines (30) | spec and builder only | a catalog entry (costs, recipes, research) and a factory route first, which `asset-promote` will not invent; then the same migration |

Only `assembly_g1`, `assembly_g2` and `drawing_extrusion_g3` have no style problems today; all three still miss a coverage range (Assembly bakes its paint).

### Migration state (2026-09-18, later the same day)

Strict by default since this date. **Migrated and strict**: burners (4), process chambers (3), compressors (4), shops (Machine Works and Assembly G1–G4). Each builds with no style or coverage problems and passes its ladder preview in Godot (candidate, legibility and ladder tests). **Still `"style_enforcement": "report"`**: forming, generators, hydro, lances, retorts, steam engine, turbines.

What the migrations changed, beyond removing port collars and ending runs at `port_back()`:

| Family | Art and data changes |
| --- | --- |
| Process chambers | Heat throat, launder and the carbon and iron hoppers are declared as the builder's own bodies (`port_fitting(own_body=True, width, band_u)`: a class strap across the top, chevrons along both sides). G2 gains TL3 switchgear on the pouring side (accents 0.2 → 3.2 %); G3 gains kick plates and a pouring-pit barrier in safety yellow (2.0 → 3.2 %); G3's yellow carbon-gate lever beside the port is plain iron |
| Compressors | The kit fits the mechanical and air ports. G4's brass fittings are stainless and its handwheels beside the ports are no longer yellow. Owner-approved exceptions are declared in the spec: G2's computer unit (`material_waivers`), G2's black guardrails, G3's red air receiver as a declared `pressure_vessel`, G3's thin painted shell (`coverage_overrides`) |
| Shops | The builder no longer flattens the kit materials or bakes a burgundy paint: Machine Works and Assembly use the token materials and the **power factory**, so the industry paint reaches them at runtime (manufacturing orange today). The conveyors are own-body fittings. Machine Works' bearing oil cups are brass (TL2 required accent). Assembly G2 gains the crane's conductor cables and a switchboard (accents 0.3 → 5.2 %). Assembly G3's tunnel lintel and the toggle clamps within 1 m of the ports are not yellow |

Rule changes that came out of it, all in `style_tokens.json`: glass is a TL4–TL5 material (the owner approved glass guards and office windows on the TL4 production line); TL5 has no paint floor (the grade language makes TL5 stainless and grey cabinets, not paint); signal red is TL4–TL5; the TL3 accent floor is 2 %; port bands are judged against the band area the fittings present rather than a flat 1 %.

Declared exceptions are visible: `python3 tools/validate_specs.py` prints every `material_waivers` and `coverage_overrides` entry with its reason.

Not promoted: the installed process chambers, lances and retorts are still the models built before the kit fittings. The migrated process chambers are staged and previewed; promotion waits for the owner's approval of the changed models.
