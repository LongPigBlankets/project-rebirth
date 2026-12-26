# 3. Visual language: colours, shapes and materials that separate assets

**Verdict.** The pieces of a visual language exist (a shared baked-texture library, an industry paint accent, a technology-level accent kit, a metal-polish pass, a reflectivity study) but they are spread across three code layers with three different names for the same concept, the reference values live in an ignored folder, and no check ever measures whether two buildings can be told apart at the strategy camera. The fix is one token file consumed by both Blender and Godot, a silhouette archetype per module role, a numeric legibility rule with a test, and a texture consolidation that also halves the asset tree.

## 3.1 The three layers today

| Layer | Where | What it decides | Problem |
| --- | --- | --- | --- |
| A. Blender base materials | `tools/blender/steel_builder.py:18-23` (`Kiln_Brick`, `Steelworks_Iron`, `Steelworks_Concrete`, `Steelworks_Soot`, `Steelworks_Oxide`, `Steelworks_Ember`), `power_builder.py:11,20` (timber, copper) | linear RGB, roughness, metallic per material | Values are literals in code; renamed per family by `candidate_kit.py:36-42` into `Power_*`, `Retort_*`, `Workshop_*`, so the same brick has three names and a fourth factory raises `KeyError` (`candidate_kit.py:41`) |
| B. Accent kit | `tools/blender/candidate_kit.py:56-70` | safety yellow, signal red, cable black, brass, cabinet grey, beacons, LED teal, stainless, robot orange, glass | Chosen by hand per builder; no rule ties an accent to a `tech_level`; two values were changed in the last day (signal red muted, cabinet grey darkened) because they rendered wrong in game light |
| C. Runtime paint and polish | `scripts/building_finish.gd:17-29` (`PAINT` per industry, `INDUSTRY` per kind), `:38-41` (`polish_metal`), `:3-8` (`TINTS`) | industry colour multiplied onto materials whose name contains "Blue"; metal roughness 0.32, specular 0.9 | The kind→industry table lists 14 kinds and defaults the rest to metallurgy; candidate specs call the same thing `category`, the factory parameter is `paint_industry`; Assembly bakes its colour in Blender and ignores the runtime paint |

Two colour trials are pending in the main checkout and not committed: manufacturing burgundy `(0.96, 0.44, 0.46)` → orange `(2.00, 0.95, 0.30)`, power mustard `(1.47, 1.05, 0.42)` → dark red `(1.28, 0.28, 0.22)`. Note these are multipliers over the blue-shell texture, not final colours.

Shared texture sets bound by name at runtime (`scripts/power_factory.gd:3`, `scripts/retort_factory.gd:5`): `Pilot_Kiln_Brick`, `Pilot_Chamber_Refractory`, `Pilot_Chamber_BlueShell`, `Pilot_Steelworks_Iron`, `Storage_Timber`; plus per-asset sets for copper, satin steel, coolant grey, chimney soot, oven clay, tent plastic. 242 PNGs under `assets/buildings/` contain only 46 unique files: each GLB embeds its own copy of the shared maps and Godot extracts them next to the model (the tooling scan measured this). `assets/` is 349 MB and `art_source/` 296 MB.

## 3.2 What the captures show

From the reference gallery (`.asset-image/batches/modules-1/reference-gallery/`, sw/ne/strategy at game lighting) and the ladder renders:

- **Value clustering.** Brick, black iron and soot sit in the same dark band; at the strategy camera the kiln, heat source, coking furnace, ventilation, boiler and furnace all read as a dark blob on green. The boiler is near-black in every view.
- **Silver is over-used.** Condenser, coolant valve, exhaust chimneys and generator all read as the same bright grey-white; silver also reads as "TL5 stainless" under the grade language, which is wrong for a G1 condenser.
- **Timber reads as two things.** Storage, workshop and digsite share the timber map (good); the pump's painted timber and the hydro turbine's crib read as a different, older family.
- **Accents vanish at distance.** The 3–8 % accent share is legible in the sw capture and invisible in the strategy capture, where a 6 m module is roughly 90–120 px wide.
- **Copper works.** The retort G1 is the most identifiable module in the game precisely because its hue and shape are unique. That is the standard to hit for each family's hero rung.
- **Good separations already exist between roles**: pear vessel (retort), octagon vault (heat source), pipe rack (condenser), three stacks (exhaust), wheel (hydro), low bar (shafts), tall shaft with lift (furnace), barrel vault (oven), dome (kiln).

## 3.3 One token file, two consumers

Create `data/catalog/style_tokens.json` (example in `templates/style-tokens.example.json`) and make it the only place colours, material families, accents and archetypes are defined. `tools/blender/candidate_kit.py` loads it through `--project`; `scripts/building_finish.gd` loads it with the catalog. Sections:

1. **`industries`**: id, display name, paint (linear multiplier), target sRGB swatch after the multiply, luminance band, forbidden hues for other parts. Four entries: metallurgy, manufacturing, chemistry, power. Add `agriculture` and `civic` (housing, medical, defence) now so the fourth-factory `KeyError` never returns.
2. **`tech_levels`**: TL1–TL5 rows from the grade language: allowed base materials, required and allowed accents, accent share range, forbidden materials (no stainless below TL4, no brass above TL3), tall-element accent.
3. **`materials`**: the shared library with one canonical name each and the physical values: `Shared_Brick`, `Shared_Refractory`, `Shared_BlueShell` (the paintable shell), `Shared_Iron`, `Shared_Concrete`, `Shared_Soot`, `Shared_Timber`, `Shared_Copper`, `Shared_SatinSteel`, `Shared_Stainless`, `Shared_Glass`, plus the accent set. Each entry records albedo, roughness, metallic, texture set path, `paintable: true|false`, `metal: true|false` (so `polish_metal` reads a flag instead of guessing from metallic ≥ 0.5).
4. **`archetypes`**: silhouette archetype per module role (3.5).
5. **`legibility`**: the numeric rules in 3.6.

The family renames in `candidate_kit.py:36-42` disappear: every builder uses the shared names, and factories bind by shared name. `building_finish.gd` derives `INDUSTRY` from the building's `industry` field (doc 02) instead of a hand table.

## 3.4 Colour rules with numbers

> **Changed 23 December 2026:** the owner made the four new plants the finish standard. The brightness ceiling, the silver rule, the emissive rule and the chemistry colour below follow them. Values and source: `finish_standard` in `data/catalog/style_tokens.json`.

Industry paint is the primary hue channel; luminance is the secondary channel so colour-blind players still separate industries. Proposed targets (sRGB of the painted shell in the balanced daylight look, to be measured from captures):

| Industry | Hue | Luminance target (sRGB Y) | Rationale |
| --- | --- | --- | --- |
| power | dark red (trial) | 0.20–0.28 | darkest paint; sits with black iron machines |
| metallurgy | muted blue | 0.30–0.40 | the existing blue shell, mid value |
| chemistry | oxide red, teal, blue or dark green, one per family (was plum, then forest green) | open | set by the new plants; families are in `family_accents` in the tokens; red and blue sit close to power and metallurgy, so shape tells those apart, not the ΔE rule |
| manufacturing | orange (trial) | 0.55–0.65 | brightest; reads at distance on long low machines |

Rules:

- Pairwise ΔE (CIELAB, from the captured swatches) between any two industry paints ≥ 25, and pairwise luminance difference ≥ 0.08. Test in 3.6.
- Safety yellow (TL4 accent) must stay ≥ 0.15 brighter than manufacturing orange and more saturated, or the two collide; this is the constraint that argues against the orange trial, so measure before deciding.
- Body luminance for any building, mean over its silhouette at the strategy camera, in 0.15–0.72 (0.55 before; the new plants measure 0.67–0.71) and at least 0.10 away from the surrounding ground mean; the boiler and the all-black machines fail this today and get a lighter riveted-iron value or visible brick piers.
- Silver (`Shared_SatinSteel`, `Shared_Stainless`) is a TL4–TL5 material (the new TL4 plants use pale metal and lagging widely) and a chimney material; below TL4 the G1 condenser and coolant tank move to painted steel with the chemistry accent band, which also fixes their mutual similarity.
- Emissives (ember, hot bath, beacons, LEDs) are the only surfaces allowed above luminance 0.9 (0.8 before; a fifth of each new plant sits between the two), so "hot" and "on" remain unmistakable.
- In chemistry the accent names the function: oxide red hot reactors and heaters, teal separation towers, blue gas and cooling, dark green liquids; yellow is safety only (owner, 23 December 2026). `contactor_g4` (no safety yellow) and `compressor_g3` (blue receiver, not red) are the two exceptions, recorded under `exceptions` in the tokens.
- Red stays rare (real pressure vessels at TL4; fire points were removed on 2026-09-18) as the grade language says; the power trial (dark red paint) must be dark enough not to read as a safety colour.

## 3.5 Shape rules: one archetype and one signature per role

Give every module role a silhouette archetype and a signature element, recorded in `archetypes` and checked in review (lens 1 of `REVIEWER.md`):

| Role | Archetype | Signature | Modules |
| --- | --- | --- | --- |
| Batch furnace | low mass with a door and a stack | door + stack | kiln (dome), oven (barrel vault), heat source (octagon), burner (cube with square outlet), coking furnace (twin stacks) |
| Reaction vessel | upright cylinder or pear, taller than wide | lid or neck | process chamber (drum + lid), retort (neck / bench / tower), converter |
| Rotary machine | horizontal casing on a bed | rotor axis along the port line | water wheel, turbines, generators, compressors, ventilation |
| Line machine | long low table, length ≥ 2× height | items on rollers | rolling mill, drawing & extrusion, cooling, casting, assembly |
| Tower | tall thin, height ≥ 2× width | stack mouths | exhaust variants, columns, dam intake |
| Tank | squat cylinder | hatch and level glass | coolant valve, gasholder, storage ladders |
| Frame | open truss or shelter | roof line (only workshop, housing, storage have roofs) | workshop, machine works, assembly |
| Transmission | low bar along the port line | couplings on the edge | shafts, pipes, conveyors, cables |
| Water works | in or across the river | wet strip / span | pump, water wheel, hydro turbines, dam, bridge |

Two modules of the same role in the same industry must differ in signature (kiln dome vs oven vault) or in tall element (doc 02). Where two roles collide in one building (retort G2 is a vessel inside a furnace bench) the vessel wins the hero share, as the owner's composition rule already says.

## 3.6 A legibility test

`tests/legibility_test.gd` (new), run on the reference-gallery captures and the candidate previews:

1. Isolate the building's pixels (capture once with the building hidden, once shown; diff mask).
2. Compute mean sRGB, luminance and mask area for sw and strategy views.
3. Assert body luminance band, ground contrast, accent presence at strategy zoom (≥ 4 % of mask pixels within the industry hue window, ≥ 2 % accent pixels for TL3+), and silhouette aspect matches the role archetype (height/width ratio class).
4. Pairwise: for buildings in the same lineup, ΔE between mean colours ≥ 12 and silhouette mask XOR ≥ 20 %.
5. Simulate deuteranopia (a 3×3 matrix on the swatches) and re-run the ΔE check for the industry paints.

The reference gallery is regenerated by `tests/asset_preview_capture.gd`, so the test costs one extra pass; failures name the building and the rule.

## 3.7 Texture consolidation

- Move the 46 unique maps into `assets/shared/materials/<set>/{color,normal,roughness|orm}.png` and create one `StandardMaterial3D` resource per shared material; factories bind by shared name (the current pattern, with one path table instead of five).
- Builders stop packing images into the exported GLB (glTF export `export_image_format='NONE'` for shared materials; keep packing only for genuinely per-asset bakes such as copper). Godot then imports geometry only, which removes the 5× duplication, roughly 200 MB of tracked PNGs, and the per-GLB `.import` churn.
- `art_source/*/textures/` mirrors go the same way; keep the editable `.blend` packed only where it must be inspected offline.
- Resolutions stay 1024/512/256 (`heat_pilot_builder.py:49`); a 2K set is only justified for the paintable shell.

## 3.8 Materials and reflectivity

Keep the adopted stack from the reflectivity study (`polish_metal`: roughness 0.32, specular 0.9; sky contribution 0.75, ambient floor 0.58): it is free and it works in the Compatibility renderer, whereas reflection probes bleed terrain and screen-space reflections are unsupported. Move the numbers into `style_tokens.materials` so the polish reads a `metal: true` flag rather than `metallic >= 0.5`, which today also polishes brass and copper.

## 3.9 Order of work

1. Write `style_tokens.json` from the current values (no visual change), point `candidate_kit.py` and `building_finish.gd` at it, delete the family rename table and the hand `INDUSTRY` table. Rename `category` → `industry` in the specs.
2. Decide the two paint trials using the numeric rules: capture the four swatches on the blue shell at the strategy camera, measure ΔE and luminance, check safety yellow separation and deuteranopia; record the decision in `docs/asset-workflow/grade-language.md`.
3. Texture consolidation and GLB export change; rebuild the installed assets through their builders (all are reproducible) and re-run the asset tests.
4. `legibility_test.gd` on the reference gallery; fix the failures it names (expected: boiler value, silver G1 condenser and tank, coking furnace and heat source similarity at distance).
5. Apply archetype and signature checks in every new design review.
