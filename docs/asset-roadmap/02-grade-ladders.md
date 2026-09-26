# 2. Grade ladders: making G1 → G4+ readable for every ladder

**Verdict.** The design rule set for ladders is strong and mostly followed in the candidate batch: monotonic ladders, drop-in contracts (same footprint and ports per ladder), a visual technology-level scale (TL1–TL5) separate from grade, and industry paint. What is missing is durability and enforcement: the TL language lives in an ignored folder, `tech_level` has no consumer in code, the catalog has no notion of ladder or grade, nothing checks that rungs keep their contract or that their visual cues escalate, and there is no standard ladder review artefact. Readability at strategy distance is the open risk: side by side the rungs read; alone at 100 m most modules collapse into similar dark clusters.

## 2.1 What exists

- **Ladder definitions** are prose tables in `docs/design/buildings-and-modules.md` (§3 module ladders, §4 buildings) with the multiplier ladder (throughput 1/2/4/8/16×, energy 1/1.5/2.25/3.375/5.06×, labour 1/2/1.5/1/0.5→0×). The uncommitted catalogue edit in the main checkout makes that doubling ladder authoritative over the older 1.0/1.4/1.9/2.5 text.
- **Installed ladders**: Retort G1/G2/G3 (`retort`, `brick_retort`, `alloy_retort`: same 4×3 footprint and `gas_out` east at 0.45 m, `docs/retort-ladder-assets.md`), Workshop G1/G2 (`workshop`, `advanced_workshop`, with the ID trap documented in `docs/asset-workflow/examples/workshops.md`), Exhaust (two visual variants, same contract, `docs/exhaust-chimneys.md`), Hydro G1 (water wheel), Generator G1, Mechanical transmission G1 (four shaft pieces), Iron and Steel goods G1–G4 (`data/catalog/grades.json`).
- **Built candidate ladders** (staged in `.asset-image/builds`, specs partly uncommitted): Burner G1–G4, Compressor G1–G4, Process Chamber G2–G4, Rolling Mill G1–G3, Drawing & Extrusion G1–G3, Assembly G1–G4, Generator G2–G4, Injection Lance G1–G2, Steam G1–G3 plus the owner-selected radial sCO₂ design, Hydro G2–G3 plus five dam widths.
- **Visual technology levels** (`.asset-image/batches/modules-1/GRADE-LANGUAGE.md`, draft): TL1 craft timber → TL2 brick and cast iron with brass → TL3 painted steel with first electrification and yellow hooks (the fire point was removed on 2026-09-18) → TL4 industry-colour paint, safety yellow, hazard stripes, red vessels, pipe bands, stack lights → TL5 stainless and light-grey cabinets, glass guards, LED strips, orange robots. Rules: red is rare, ladders start with brick (TL2 at the earliest), accents 3–8 % of visible surface on the sw/ne camera faces, level cue near the power input and on one tall element, accents must be functional.
- **Data**: every candidate spec carries `tech_level` (2–5) and `category`; `data/catalog/buildings.json` carries neither, nor `ladder` or `grade`. `scripts/building_finish.gd:23-29` maps 14 kinds to an industry by hand and defaults everything else to metallurgy.
- **Enforcement**: `tests/retort_integration_test.gd` checks the retort contract per rung; `tests/shaft_network_test.gd:21-40` checks the shaft family's contract exhaustively; `tests/candidate_asset_test.gd` checks each candidate alone. Nothing checks a ladder as a set.
- **Review artefacts**: ad hoc ladder renders exist for burners, compressors, retorts, process chambers, rolling mills, drawing & extrusion, generators, lances and hydro (`review_render.py` accepts several `--glb`), but they are not produced by default and the game preview has no ladder lineup mode.

## 2.2 Evidence from the ladder renders

Judged from the Blender ladder renders in the staging folder (sw view):

| Ladder | Reads as a ladder? | Why / what fails |
| --- | --- | --- |
| Retort G1 → G2 → G3 | Yes, strongly | Three different materials and silhouettes (copper pear, brick bench with stage, tall steel vessel on a frame); the constant east outlet anchors the family |
| Compressor G1 → G4 | Yes | Brick house → open iron engine with receiver → red receiver, yellow crane, grey cabinets → stainless skid with LED strips; TL cues escalate exactly as the language says |
| Process Chamber G1 → G4 | Yes | Blue vault → brick open hearth with stack → converter with yellow platform → sealed stainless vessel in a frame; hero vessel grows each step |
| Rolling Mill G1 → G3 | Partly | All three are the same blue-grey iron mass; G2 and G3 are distinguished by size and clutter rather than by material era; the reheat furnace brick on G1 is the strongest cue |
| Hydro G1 → G3 | Partly | Wheel → timber flume turbine → concrete Pelton platform. The G2 timber crib reads older than the iron-geared G1 wheel and older than its declared TL3; the G3 platform reads as unfinished concrete without the dam |

Common failure at strategy zoom (the reference gallery captures): every module is a dark cluster on green, brick and iron have similar value, silver reads white, and the 3–8 % accent share vanishes below ~120 px of building width. The rungs are legible as a lineup, not as an individual building seen from the strategy camera, which is the case the design doc leaves open (`docs/design/buildings-and-modules.md` §6: "Should a module's grade be visible in the building's silhouette at far zoom, or only on inspection?"). The recommendation below answers that question: yes, through one tall element and the industry paint, backed by a UI grade badge.

## 2.3 The rule: every step up a ladder changes at least two of three cues, and keeps one anchor

Adopt this as the ladder authoring rule and test it.

**Cue A — Hero scale.** The defining element (vessel, casing, stand, rotor) grows by at least 25 % in height or diameter, or the module gains a second storey or platform. Measured from `<id>_metrics.json` bounds; asserted monotonic per ladder.

**Cue B — Material era.** The TL steps up or the dominant material family changes: brick and cast iron → painted steel → stainless and glass. `tech_level` must be non-decreasing along a ladder and each rung's dominant material family must match its TL row.

**Cue C — Accent count.** Number of distinct accent materials (from the kit list: safety yellow, signal red, cable black, brass, cabinet grey, beacons, LED teal, stainless, robot orange, glass) increases by at least one per step from TL3 up, within the surface budget.

**Anchor.** One silhouette feature stays fixed across the ladder so the family reads as one thing: the retort's low east outlet, the burner's square heat outlet, the compressor's east air flange, the hydro ladder's east coupling at 1.05 m. The anchor is the drop-in contract made visible; record it in the ladder registry as `anchor`.

**Far-zoom cue.** Each rung declares one `tall_element` (stack, tower, crane, tank, cabinet) whose height is monotonic along the ladder and whose top carries the TL accent (lamp, beacon, stack light). At the strategy camera the tall element is what distinguishes rungs, so it is the element the phase sheet and the ladder sheet must show.

## 2.4 Data: a ladder registry and catalog fields

Add `data/catalog/ladders.json` (example in `templates/ladders.example.json`):

```json
{
  "id": "burner",
  "name": "Burner",
  "role": "thermal.heat",
  "industry": "metallurgy",
  "contract": {"footprint": [3, 3], "ports": ["fuel_in", "air_in", "heat_out", "exhaust_out"]},
  "anchor": "square refractory heat outlet on the east edge at 1.05 m",
  "tall_element": "stack",
  "rungs": [
    {"grade": 1, "building": "burner_g1", "tech_level": 2, "type_name": "Firebox / grate"},
    {"grade": 2, "building": "burner_g2", "tech_level": 3, "type_name": "Forced draught"},
    {"grade": 3, "building": "burner_g3", "tech_level": 4, "type_name": "Recuperative"},
    {"grade": 4, "building": "burner_g4", "tech_level": 5, "type_name": "Oxy-fuel"}
  ],
  "capability": {"heat": [1, 2, 3, 4]},
  "multipliers": "doubling"
}
```

And on each building (catalog and candidate spec): `ladder`, `grade`, `tech_level`, `industry` (rename the spec's `category` to `industry`; `scripts/building_finish.gd` derives `INDUSTRY` from the catalog instead of its hand table). `grades.json` already carries `icon_modifier` for goods; give buildings the same field so the build menu and inspector can show a grade badge (G1–G5 chip) without a new UI concept.

## 2.5 Enforcement: a ladder test

`tests/ladder_test.gd` (new), driven by `ladders.json` and the metrics JSON files:

1. Every rung exists in the catalog (or in a candidate spec, when run by the preview harness) and shares the registry contract: identical footprint and the same port ids, directions, classes and heights, unless the rung declares an explicit `contract_delta` (the retort G3's added inputs, the generator G4's 2.4 m coupling).
2. `tech_level` non-decreasing; `grade` strictly increasing; `type_name` distinct.
3. Hero and tall-element heights from metrics are non-decreasing (cue A and far-zoom cue).
4. Accent material count non-decreasing from TL3 up (cue C), surfaces within budget.
5. Names follow the pattern `<Ladder> G<n> · <Type name>` (see 2.7).
6. A render check, run with the ladder sheet: silhouette masks of adjacent rungs from the strategy camera differ by at least 20 % of pixels (cheap XOR on the alpha of an isolated capture), so "re-dressed copies" fail.

The candidate export can pre-check 1–5 from the spec so a builder learns about a broken contract before the Godot run.

## 2.6 The ladder sheet as a standard artefact

Make the ladder lineup a first-class output of both review tools:

- `review_render.py --ladder <ladder_id>` lays out every rung in grade order with `--show-ports`, sw and south views, plus a strategy-distance strip (small tiles) so far-zoom readability is judged in the same image.
- `tools/asset-preview <id> --ladder` places every rung of the ladder in one row on the real map (the `--batch-lineup` mechanism exists; this just selects the rungs from the registry) and captures sw, ne and strategy.
- Each rung's phase sheet (doc 01) uses the same camera so process animation is compared across the ladder too.

## 2.7 Naming

Installed names mix conventions: "Retort G1/G2/G3", "Rudimentary Workshop → Workshop", "Shaft: Straight", "Rudimentary Magnetic Generator", "Ultra High Temperature Process Chamber G3". Standardise display names to `<Ladder> G<n> · <Type name>` ("Burner G2 · Forced draught", "Hydro G3 · Impulse turbine") and keep IDs stable. The design doc's descriptive rung names (Firebox/grate, Forced-draught, Recuperative, Oxy-fuel) become `type_name`. Buildings outside a ladder keep plain names. Old display names migrate as the shaft rename did (`docs/early-power-buildings.md`).

## 2.8 Per-ladder assessment and required fixes

| Ladder | Rungs (status) | Contract | Readability fix needed |
| --- | --- | --- | --- |
| Retort | G1 installed · G2 installed · G3 installed | 4×3, `gas_out` E 0.45; G3 +3 inputs | None visually; add registry entry and badge; G3's coolant/electricity/inert ports break the strict contract and must be declared as `contract_delta` |
| Burner (replaces Heat Source) | G1–G4 built, builder uncommitted | 3×3, `heat_out` E 1.05 square; G1 also `air_in` S; G3+ `exhaust_out` N 3.2 | Commit; G1's south air inlet differs from G2–G4's north one, decide one side; the installed Heat Source has three heat outlets and must be retired or mapped to G1 |
| Process Chamber | G1 installed · G2–G4 built (animation-ready groups) | 5×5, five ports; G3+ `coolant_in` | Hero vessel already grows; needs the Tilt/PourStream phases (doc 01) and the square heat inlet from G2 up |
| Compressor | G1–G4 built | 4×3; G1 `mechanical_in`, G2+ `electricity_in` | G1 → G2 changes the input class (shaft to electricity), so the drop-in contract breaks by design; record as `contract_delta` and show it in the build menu |
| Generator | G1 installed · G2–G4 built | 3×3 W/E 1.05; G4 4×3 with 2.4 m input | G4's high-speed coupling is a second contract (turbogenerator line); keep as a documented delta |
| Steam | G1–G3 built + radial sCO₂ | 3×3 → 4×3 → 6×3, steam in N 3.08 | Footprint grows per rung (allowed: prime movers are not drop-in); radial sCO₂ selected by owner 2026-09-26; axial candidate removed |
| Hydro | G1 installed · G2–G3 built · dam 5 widths built | 3×3 river-bank rule; G3 2×2 inside dam | G2 timber flume contradicts TL3 and "ladders start with brick" — rebuild forebay in brick/iron; G3 depends on doc 06 |
| Rolling Mill · Drawing & Extrusion | G1–G3 built each | 6×3 | Add material-era cue: G1 brick + black iron, G2 painted with cabinets, G3 stainless guards; the current trial repaints (manufacturing → orange) will do most of this |
| Assembly | G1–G4 built, spec uncommitted | 6×4 conveyors at 0.8 | Baked burgundy in `shop_builder.py` ignores the runtime paint (`checks/cabinet-grey-rebuild.md`); route Assembly through the industry paint like every other family |
| Injection Lance | G1–G2 built, uncommitted | 3×3; G2 +`electricity_in` | Fine; needs the arc flipbook effect |
| Workshop | G1, G2 installed · G3 + 7 attachment rooms not started | 4×4 | Rename to the ladder pattern; attachments need the chassis-with-slots design first |
| Mechanical transmission | G1 (4 shaft pieces) installed · G2 Shaft Drive · G3 Direct Drive not started | 3×3 two-way 1.05 | Fine; G2/G3 are unspecified beyond names |
| Exhaust | Smoke Tower (rudimentary) · Exhaust Tower (chimneys) installed | 3×3, `exhaust_in` S 3.2 | Same contract, different visuals; make them G1/G2 formally |
| Ventilation · Cooling · Casting Mould · Carbon Source · Crusher · Water Pump · Boiler · Furnace | G1 installed (except crusher) · higher rungs not started | various | Specs needed; Furnace G2 (arc furnace) is the first metallurgy gate and should be next after the burners |
| Everything else in the design doc | not started | — | See the backlog in doc 04 |

## 2.9 Order of work

1. Commit the main checkout's ladder work (burner, generator, lance and process-chamber builders and specs; dam entries in `hydro.json`).
2. Move `GRADE-LANGUAGE.md` into `docs/asset-workflow/grade-language.md`, with the two owner colour trials recorded as pending decisions.
3. Add `ladders.json`, the four catalog fields and the grade badge; write `ladder_test.gd`; add `--ladder` to both review tools.
4. Fix the two visual contradictions found above (hydro G2 forebay, assembly paint) before promoting those families.
5. Apply the three-cue rule when authoring every remaining ladder.
