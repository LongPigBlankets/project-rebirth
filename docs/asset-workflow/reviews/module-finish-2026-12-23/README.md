# Finish review of every in-game module, 23 December 2026

> **Owner's decision, 23 December 2026: "Use new plants' look".** The Petroleum Refinery, Petrochemical Plant, Chemical Plant and Polymer Works are the finish standard. The written rules were changed to match, and verdicts that rested only on the old rules were corrected.
>
> **The owner also asked for the shared causes to be fixed.** That is done in the game's code, with no model file changed.
>
> **Same day: any chemistry module may use any of the four plants' accent colours.** The 32 chemistry modules below are repainted that way.
>
> **Same day: the pale look does not go below Tech Level 4** ("No, keep them darker"). Fifteen pale Tech Level 2 and 3 modules were darkened to match.
>
> **Same day: colour by function, chemistry only, and the specific faults put right** ("ok implament it and then look to the more specific mistakes you identified in textures and materials and finishes"). See [The open faults](#the-open-faults).

It covers all 295 buildable modules at `69e1bf4d`, each judged against its Tech Level and against the four plants.

| | Fine | Small fix | Needs rework |
|---|---|---|---|
| First review, old rules | 118 | 149 | 28 |
| Same pictures, new standard | 118 | 155 | 22 |
| After the shared fix | 213 | 65 | 17 |
| With chemistry repainted | 228 | 50 | 17 |
| With Tech Levels 2 and 3 darkened | 244 | 45 | 6 |
| With the copper pipes | 248 | 45 | 2 |
| **Now, with the open faults fixed** | **293** | **2** | **0** |

By Tech Level:

| Tech Level | Fine | Small fix | Rework | Fine now | Small fix now | Rework now |
|---|---|---|---|---|---|---|
| 1 | 12 | 5 | 0 | 17 | 0 | 0 |
| 2 | 25 | 48 | 7 | 78 | 2 | 0 |
| 3 | 19 | 27 | 13 | 59 | 0 | 0 |
| 4 | 35 | 38 | 1 | 74 | 0 | 0 |
| 5 | 24 | 37 | 1 | 62 | 0 | 0 |
| 6 | 3 | 0 | 0 | 3 | 0 | 0 |

Look first at [the open faults before and after](sheets/12-open-faults.jpg), [examples before and after](sheets/03-before-after.jpg), [the chemistry repaint](sheets/04-chemistry-colours.jpg), [the darkened modules](sheets/05-darker-levels.jpg), [the installed pipes](sheets/07-pipes-installed.jpg), [the new conveyor pieces](sheets/08-conveyor-pieces.jpg), [how belts are laid](sheets/11-conveyor-routes.jpg) and [the works with merges](sheets/09-works-merges.jpg), then every module before and after: [1](sheets/after-01.jpg), [2](sheets/after-02.jpg), [3](sheets/after-03.jpg), [4](sheets/after-04.jpg), [5](sheets/after-05.jpg), [6](sheets/after-06.jpg). The older sheets show the game before the fix, with the first verdicts printed on them.

- **Fine:** right for its level; any note is minor.
- **Small fix:** a setting, a texture or one repaint puts it right.
- **Needs rework:** its main materials say the wrong level, or it was never finished. The shapes can mostly stay.

## What the decision changed

**Six verdicts went from rework to small fix:** `boiler_g2`, `kaplan_turbine`, `process_column_g2`, and the electrical, mechanical and chemical `workshop_room` G2. They were marked down for being pale at Tech Level 4, and the plants are just as pale. "White" was also dropped as a fault from the other Tech Level 4 and 5 modules, and "no industry green" from 17 chemistry modules.

**Rules changed**, all from measurements of the four plants:

| Rule | Before | Now | What the plants show |
|---|---|---|---|
| Average brightness on screen | 0.15–0.55 | 0.15–0.72 | 0.67–0.71 |
| Only lamps and hot metal go above | 0.8 | 0.9 | a fifth to a quarter lies above 0.8, 0.1% or less above 0.9 |
| Paint share at Tech Level 4 | 8–25% | 2–25% | 2–13% in strong colours besides yellow |
| Silver and pale metal | Tech Level 5 only | Tech Levels 4 and 5 | used widely at Tech Level 4 |
| Large red parts | pressure vessels only | also oxide-red heaters and furnaces | Petrochemical Plant, 12% red |
| Chemistry colour | forest green `#2e6b3e` | the plants' own colours, one per family | see below |

| Plant | Main accents |
|---|---|
| Petroleum Refinery | oxide red `#983124` |
| Petrochemical Plant | oxide red `#983b32`, dark red `#70342f` |
| Chemical Plant | teal `#487976`, blue `#21528e` |
| Polymer Works | dark green `#184c3c`, patina `#427468` |

The first review said the plants use no green. That was wrong: Polymer Works does, darker and cooler than the forest green. The values are in `finish_standard` in [style_tokens.json](../../../../data/catalog/style_tokens.json), with the source. The rule texts changed are [style.md](../../style.md), [DESIGN-RULES.md](../../batches/modules-2/DESIGN-RULES.md), [GRADE-LANGUAGE.md](../../batches/modules-1/GRADE-LANGUAGE.md), [03-visual-language.md](../../../asset-roadmap/03-visual-language.md) and [11-tooling-order.md](../../../asset-roadmap/11-tooling-order.md).

**The chemistry repaint.** Each family keeps one accent at every grade, so it stays recognisable. I chose which family takes which; it is one line per family in the tokens (`family_accents`).

| Accent | Families |
|---|---|
| Oxide red `#983124`: hot reactors | gas reactor, alloy retort |
| Teal `#487976`: separation towers | process column, contactor, fractionating tray, condenser, chemical workshop room |
| Blue `#21528e`: gas and cooling | compressor, gas storage, coolant tank, particulate filter |
| Dark green `#184c3c`: liquids | liquid storage, liquid filter, liquid reactor, electrolyser |

13 modules changed from forest green, and 19 at Tech Levels 4 and 5 that had no chemistry colour gained one. The accent covers 2–25% of each on screen, and matches the plants under the same light. Lower-level modules with no painted parts stay bare.

**The darker levels.** Riveted iron with brass at Tech Level 2; grey-green painted steel at Tech Level 3. `separator_g2` and `hydro_turbine` also gained their industry colour. The 15 modules: `condenser`, `coolant_valve`, `process_column_g1`, `joining_g2`, `furnace_g2`, `separator_g2`, `hydro_turbine`, `steam_turbine`, `modern_workshop`, `workshop_room_tools_g2`, `workshop_room_computer`, `machine_tool_g2`, `rolling_mill_g2`, `particulate_filter_g2`, `heat_battery_g1`.

## Pipes and conveyors

**Pipes: installed.** The four water pipes and the pump's outlet are now copper with bolted iron flanges, true bends and proper stands, in the shapes of the reviewed kit on `asset-pilot/materials-pipes-heat-review`. Cold water has blue bands and hot water orange. They carry no flow arrows, because water runs either way. Heights and connections are unchanged. [The first trial](sheets/06-pipes-and-belts.jpg) is kept for comparison.

**Conveyors: corners, merges and middle sections built,** for all four grades, single and double.
- **Middle sections are automatic.** Straight belts of one kind laid end to end draw as one belt with one motor. A run ends at a corner, a merge or a change of grade.
- **Corner:** driven rollers at Grades 1 and 2, a curved belt at Grades 3 and 4. One tile, or 2 × 2 for a double.
- **Corners are never placed by hand** (owner, 23 December). The player clicks where a belt starts, then where it should go. The belt finds the way with the fewest bends, goes round what is in between, and puts the corners in itself. [How it looks](sheets/11-conveyor-routes.jpg).
  - Each further click adds an anchor. R bends it the other way. Right-click takes the last anchor back. A double click, Enter or ✓ builds.
  - A one-tile section, new for every grade and width, fills odd lengths, so every tile can be reached.
  - A route that starts at the end of a standing belt, or ends at a merge, joins it. The whole route lies on one level and is paid for in full or not built.
- **Merge:** a straight piece with a roller table at its side. The double takes a pair, or two singles. It also works as a split.
- **At the works,** three merges replace the plain sections where side belts leave the main belt. The route is unchanged.

The eight merges are in the Transport menu and still placed by hand. Corners and merges cost the same as a straight section, and a one-tile section half, which is provisional. Goods do not travel on any conveyor yet. The new pieces are not part of the 295 counted above.

**Build-menu pictures** are up to date: 24 added and 202 retaken with `tools/building_pictures.gd`. The other 75 had not visibly changed. The 42 changed in the last round that have a picture were taken again. [The menu now](sheets/10-build-menu.jpg).

## Questions for the owner

- **Parts added by code:** are the LED strips, chimney bands and boiler handrail right as they are?
- **`apartment_g1`** is far more decayed than anything else. Keep it only if it is meant as a ruin.

## The open faults

Of the 45 small fixes and 2 reworks, 41 were repaired, 4 were marked wrongly and 2 need new models. With the three colour changes that is 44 modules changed. [Before and after](sheets/12-open-faults.jpg), [from 170 m](sheets/13-open-faults-far.jpg), [from behind](sheets/14-open-faults-back.jpg), [on the map by day, at night and in rain](sheets/15-open-faults-map.jpg).

**Colour by function, chemistry only.** Oxide red is hot, teal separates, blue is gas and cooling, dark green is liquid. Yellow is for safety only. Two exceptions are written into the rules: `contactor_g4` has no safety yellow, and the receiver on `compressor_g3` is blue although pressure vessels may be red. `contactor_g3` keeps the yellow on its pump skid. The catalogue has `contactor_g4` at Tech Level 5, not 4; there the required accent is the LED strip, which it has.

| Cause | Modules | What was done |
|---|---|---|
| Near-black iron | joining, machine tool, press, particulate filter, gas storage and drawing G1, boiler, heat source | Dark cast iron, matt instead of black gloss; brass bands on the boiler |
| Yellow, orange or paint at Tech Levels 1 and 2 | pump, tool room, settling tank, valve, mine waste, surface treatment, separator G1 | Bare timber or iron |
| No LED strip at Tech Level 5 | advanced workshop G4, rolling mill G3, both supercritical turbines, transformer G2, alloy retort | A strip added to each |
| No safety yellow at Tech Level 4 | boiler G2, Kaplan turbine, process column G2, drawing G2 | Existing rails, crane beam and guide painted; the boiler gained a handrail |
| Mirror domes and spheres | gas storage G3, process column G3 | Brushed steel |
| Wood grain | bridge, machine works, assembly G2 | Grain laid along each piece, at real size |
| Pale sheet roofs | workshop, advanced workshop, forge G2 | Boards, slate and dark sheet |
| Crop fields | both industrial farms | Growth patches, turned tiles, uneven height |
| Single cases | crusher G2, block station, gas storage G2, chimneys, marine G1, drawing G3, both reworks | See the table |

It is all done in the finishing step, so no model file changed. **Eight modules carry small parts added by code:** the six with LED strips, the bands on the chimneys and the handrail on `boiler_g2`. They belong in the models the next time those are rebuilt. `drawing_extrusion_g3` shows its medium version at distance, because its far version lacks the guards.

**Iron kept dark.** The first version of the cast iron was too pale, against the ruling to keep lower levels darker. It is now `#40423e`, beside the `#383734` of `condenser` and `coolant_valve`, on all ten modules that use it. The vessels of `mine_waste_handling_g1` were still galvanised and are now dark iron too. [Before this round, too pale, and now](sheets/16-dark-iron.jpg), by day and at 23:00.

| Average brightness | Before this round | Too pale | Now |
|---|---|---|---|
| `boiler` | 0.31 | 0.43 | 0.36 |
| `gas_storage_g1` | 0.29 | 0.40 | 0.31 |
| `joining_g1`, with its paler floor | 0.26 | 0.41 | 0.38 |

**Not fixed:** `food_hall` and `kitchen` repeat one oven model three times and twice. They need one or two more oven models.

## The shared fix

One finishing step, [shared_finish.gd](../../../../scripts/shared_finish.gd), now runs on every building after it is made. It works on copies, so models and their own materials stay as they were.

| | Fault, as reviewed | Modules | What was done |
|---|---|---|---|
| **B** | Shared steel, enamel and concrete textures are nearly blank | 95 | Two new wear textures, for metal and for concrete, laid over plain surfaces in real metres |
| **C** | Brick courses about 38 cm high | 41 | Brick drawn about 3.7 times smaller, so a course is about 10 cm |
| **A** | Flat colour with no grain | 21 | They now use the reference plants' own grain finish. Crop fields were left alone |
| **D** | Brick with no picture, or a blurred tartan | 6 and 4 | Kiln brick added; on the ovens and kiln the modelled bricks show instead |
| **E** | Iron too dark, slabs too pale | 9 and 7 | Iron raised to gunmetal, slabs toned down |
| **H** | Blurred chequer roof, opaque teal glass | 5 and 10 | Plain slate-grey roof, see-through glass |
| **F** | No industry colour at Tech Levels 4 and 5 | 44 | Painted on one or two parts of each |
| **G** | Too much paint at Tech Level 2 | 5 | Back to bare iron. `process_chamber` keeps its painted lid; the other four have all their paint in one mesh, so none could stay |

## Order of work now

1. **More oven models** for `food_hall` and `kitchen`.
2. **Move the parts added by code into the models** when those eight are next rebuilt.

## Yardsticks

**Tech Level.** Grade is not Tech Level: `armoury_g3` is TL4, for example.

| Level | Look | Paint | Must have |
|---|---|---|---|
| 1 | Timber, rope, stone footings; iron only as straps and nails | 0% | |
| 2 | Brick, dark cast and wrought iron, riveted plate, slate | 0–10% | brass |
| 3 | Dark painted steel, porcelain, grey boxes, north-light roofs | 0–25% | black cables |
| 4 | Pale and painted steel with one or two accent colours, pipe bands, stack lights | 2–25% | safety yellow |
| 5 | Stainless, light cabinets, glass guards, few loose pipes | 8–25% | teal LED |
| 6 | Advanced automated process equipment | 6–25% | teal LED |

Sources: [style_tokens.json](../../../../data/catalog/style_tokens.json) (percentages, colours, brightness 0.15–0.72, required accents); [GRADE-LANGUAGE.md](../../batches/modules-1/GRADE-LANGUAGE.md) (the look of TL1–5, still marked a draft; its industry colours are superseded by the tokens); [style.md](../../style.md) and [blender.md](../../blender.md) (surface quality); [03-visual-language.md](../../../asset-roadmap/03-visual-language.md) and [04-production-standard.md](../../../asset-roadmap/04-production-standard.md) (silver from TL4; earlier repaint notes).

**No rule is written for:** the look of TL6 beyond its row in the tokens; an industry colour for mining and defence; and the Tech Level of the modules marked "assumed" in the table.

**Reference plants.** Petroleum Refinery, Petrochemical Plant, Chemical Plant and Polymer Works, all G1 and TL4. They are uncommitted files in the Codex worktree `production-assets-and-extraction`, branch `codex/production-assets-and-extraction`. I only read them. Their finish is painted-on vertex colour with the `wellhead.gdshader` grain, streaks and yard stains, darker feet, crisp seams, and yellow stairs and rails. They have no image textures and no distance versions, and their files are 58–90 MB each.

## Near, medium and far

221 modules have three distance versions and keep their colour well: the typical change from near to far is 2%. Four [visibly change](sheets/02-distance-versions.jpg): `garden_g1` and `garden_g2` lose their timber sides and crops, `drawing_extrusion_g3` loses its guards, and `burner_g3` loses its ladder rungs. I compared all 217 by measurement and looked at the 16 with the largest differences.

The other 74 have one version at every distance: all mining modules, the flat and grained craft buildings, fortifications, farms and `apartment_g1`. That affects speed, not finish.

## How it was checked

Each module was built by the game's own code and photographed in the game's default look at 11:00 under a clear sky, on neutral ground, from one angle. Every sheet shows the whole module, a close view 3.2 m high, and the four references on top. I viewed all 32 sheets. Material data was read from the running game. "Shows texture" is the share of surface area, slab included, whose colour texture varies by at least 1.8%. Paint share is also by surface area, slab included, so a big slab lowers it.

**After the fix:** all 295 were photographed again from the same angle and compared side by side at small size, with close-ups of about 40. "After the shared fix" is judged from those and from the colour measurements. A new test, [shared_finish_test.gd](../../../../tests/shared_finish_test.gd), passes. The 51 related tests give the same failures as an untouched copy of the code: 13 fail or print errors on both.

**The open faults:** all 50 modules concerned were photographed again before and after, from the front, from behind and from 170 m. 28 of the changed modules were also placed on the real map by day, at night and in rain; the left pictures on that sheet are from before any of the finish work, not just this round. The finish test passes with 743 checks; 68 related suites were run, and those that fail also failed before this round. The finish test now also prints seven harmless "material is null" messages, which `workshop_asset_test` already printed.

**Frame cost of the wear layer: about 1.1 ms** of a 36 ms frame, with 60 large modules in view at 3600 × 2025 on this Mac. Two runs, switching the layer on and off about 30 times each, gave 1.06 and 1.13 ms. An earlier single run gave 0.8 ms at a frame of 19 ms. A later report said the frame rate had not been measured; for this layer that was wrong. The first building of a changed kind also takes up to 44 ms longer to appear, later ones about 1 ms.

**Not checked:** the other looks; night, rain, the back and the real map for modules outside this last round; modules working, damaged or under construction.

## Every module

Letters are the shared faults A, B and C above. D–H are written out. "Files" is how the surface is made.

### Tech Level 1

| Module | Grade | Industry | Level from | Files | Verdict as reviewed | Fault as reviewed | After the shared fix | Against the references | Sheet |
|---|---|---|---|---|---|---|---|---|---|
| `separator_g1` | 1 | metallurgy | catalogue | texture set | small fix | Black glossy iron tanks and pipes with brick read as TL2; TL1 is timber, rope and stone with iron straps only; C: brick too large | fine: tanks and pipes now timber | Texture present, but brick is far out of scale | [tl1-01](sheets/tl1-01.jpg) |
| `workshop` | – | manufacturing | roadmap | texture set | small fix | Largest surface is a pale corrugated sheet roof; the TL1 roof is thatch or plank | fine: board roof | Real texture; as strong as the references or stronger | [tl1-01](sheets/tl1-01.jpg) |
| `workshop_room_tools` | 1 | manufacturing | catalogue | texture set | small fix | Blurred chequer roof, orange sign (no paint at TL1), flat teal glass | fine: sign now bare boards | Real texture; as strong as the references or stronger | [tl1-01](sheets/tl1-01.jpg) |
| `coolant_tank_g1` | 1 | chemistry | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl1-01](sheets/tl1-01.jpg) |
| `garden_g1` | 1 | agriculture | **assumed** | texture set | fine | Right for the level | fine | Different subject (planting); detail comparable | [tl1-01](sheets/tl1-01.jpg) |
| `mine_control_g1` | 1 | mining | **assumed** | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl1-01](sheets/tl1-01.jpg) |
| `bridge` | 1 | civic | roadmap | texture set | small fix | Wood grain waves run across the planks instead of along them | fine: grain runs along each plank | Weathering shows; comparable | [tl1-01](sheets/tl1-01.jpg) |
| `campfire` | – | civic | **assumed** | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl1-01](sheets/tl1-01.jpg) |
| `digsite` | – | civic | roadmap | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl1-01](sheets/tl1-01.jpg) |
| `latrine` | 1 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl1-01](sheets/tl1-01.jpg) |
| `medical_station` | 1 | civic | ladders | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl1-02](sheets/tl1-02.jpg) |
| `pump` | – | civic | roadmap | texture set | small fix | Pale blue painted timber over 28% of the surface; TL1 allows no paint. The roadmap already calls it a different older family | fine: bare timber | Real texture; as strong as the references or stronger | [tl1-02](sheets/tl1-02.jpg) |
| `storage` | – | civic | ladders | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl1-02](sheets/tl1-02.jpg) |
| `tent` | – | civic | roadmap | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl1-02](sheets/tl1-02.jpg) |
| `watchtower` | 1 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl1-02](sheets/tl1-02.jpg) |
| `fortification` | – | defence | roadmap | texture set, one distance version | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl1-02](sheets/tl1-02.jpg) |
| `trap` | 1 | defence | **assumed** | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl1-02](sheets/tl1-02.jpg) |

### Tech Level 2

| Module | Grade | Industry | Level from | Files | Verdict as reviewed | Fault as reviewed | After the shared fix | Against the references | Sheet |
|---|---|---|---|---|---|---|---|---|---|
| `burner_g1` | 1 | metallurgy | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-01](sheets/tl2-01.jpg) |
| `carbon_feeder` | – | metallurgy | roadmap | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl2-01](sheets/tl2-01.jpg) |
| `casting_mould` | – | metallurgy | roadmap | texture set | small fix | Blue paint on 22% of the surface; TL2 allows up to 10% | fine | Real texture; as strong as the references or stronger | [tl2-01](sheets/tl2-01.jpg) |
| `cooling` | – | metallurgy | roadmap | texture set | small fix | Blue paint on 40% of the surface; TL2 allows up to 10% | fine | Real texture; as strong as the references or stronger | [tl2-01](sheets/tl2-01.jpg) |
| `crusher_g1` | 1 | metallurgy | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-01](sheets/tl2-01.jpg) |
| `exhaust_tower` | – | metallurgy | roadmap | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-01](sheets/tl2-01.jpg) |
| `furnace` | – | metallurgy | ladders | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl2-01](sheets/tl2-01.jpg) |
| `heat_source` | – | metallurgy | roadmap | texture set | small fix | Featureless black lid is the largest surface | fine: dark cast-iron lid | Real texture; as strong as the references or stronger | [tl2-01](sheets/tl2-01.jpg) |
| `process_chamber` | – | metallurgy | ladders | texture set | small fix | Blue paint on 25% of the surface (TL2 allows 10%), with pale patches | fine | Real texture; as strong as the references or stronger | [tl2-01](sheets/tl2-01.jpg) |
| `process_heat_recovery` | 1 | metallurgy | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-01](sheets/tl2-01.jpg) |
| `rudimentary_ventilation` | – | metallurgy | ladders | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl2-02](sheets/tl2-02.jpg) |
| `workshop_room_forge` | 1 | metallurgy | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-02](sheets/tl2-02.jpg) |
| `advanced_workshop` | – | manufacturing | roadmap | texture set | small fix | Pale flat sheet roof instead of slate; brick base is untextured pink | fine: slate roof in courses | Real texture; as strong as the references or stronger | [tl2-02](sheets/tl2-02.jpg) |
| `assembly_g1` | 1 | manufacturing | catalogue | texture set | **needs rework** | Floor slab and bench piers are one flat pink: the brick material has no brick picture; B: blank textures | fine | Flatter: only 24% of its surface shows any texture | [tl2-02](sheets/tl2-02.jpg) |
| `drawing_extrusion` | 1 | manufacturing | catalogue | texture set | small fix | Dark machine reads as one shape, with bright orange blocks; C: brick too large | fine: dark cast iron, less orange | Texture present, but brick is far out of scale | [tl2-02](sheets/tl2-02.jpg) |
| `flat_conveyor_g1_double` | 1 | manufacturing | catalogue | texture set | small fix | Belt is one flat brown | fine | Real texture; as strong as the references or stronger | [tl2-02](sheets/tl2-02.jpg) |
| `flat_conveyor_g1_single` | 1 | manufacturing | catalogue | texture set | small fix | Belt is one flat brown | fine | Real texture; as strong as the references or stronger | [tl2-02](sheets/tl2-02.jpg) |
| `insulation_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Safety-yellow parts; safety yellow starts at TL3; A: no grain | fine: verdict corrected, the yellow is the straw it makes, not paint | Same construction as the references but without their grain, streaks or roughness change | [tl2-02](sheets/tl2-02.jpg) |
| `joining_g1` | 1 | manufacturing | catalogue | texture set | small fix | Almost all near-black iron with no visible surface; average brightness .27; C: brick too large | fine: dark cast iron that shows its shape, stone yard | Texture present, but brick is far out of scale | [tl2-02](sheets/tl2-02.jpg) |
| `joining_g2` | 2 | manufacturing | catalogue | texture set | **needs rework** | Pale grey smooth castings on a blown-out white slab read as TL4; its own G1 is dark iron | fine | Real texture; as strong as the references or stronger | [tl2-02](sheets/tl2-02.jpg) |
| `leather_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl2-03](sheets/tl2-03.jpg) |
| `machine_tool_g1` | 1 | manufacturing | catalogue | texture set | small fix | Flat black machine on a flat pale slab; B: blank textures; C: brick too large | fine: dark cast iron that shows its shape | Flatter: only 8% of its surface shows any texture | [tl2-03](sheets/tl2-03.jpg) |
| `machine_works` | – | manufacturing | catalogue | texture set | **needs rework** | Base course and piers are flat pink: the brick material has no brick picture. Floor grain is far too large | fine: floor grain at plank size | Real texture; as strong as the references or stronger | [tl2-03](sheets/tl2-03.jpg) |
| `paper_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl2-03](sheets/tl2-03.jpg) |
| `press_g1` | 1 | manufacturing | catalogue | texture set | **needs rework** | Black machines with no visible surface on a blown-out white slab: neither can be read; B: blank textures | fine: dark cast iron that shows its shape | Flatter: only 17% of its surface shows any texture | [tl2-03](sheets/tl2-03.jpg) |
| `rolling_mill` | 1 | manufacturing | catalogue | texture set | small fix | Large orange housings, 14% paint (TL2 allows 10%); C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-03](sheets/tl2-03.jpg) |
| `surface_treatment_g1` | 1 | manufacturing | catalogue | texture set | small fix | New pale timber and a full-length orange beam look too fresh for the level | fine: older timber, dark iron beam | Real texture; as strong as the references or stronger | [tl2-03](sheets/tl2-03.jpg) |
| `textiles_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl2-03](sheets/tl2-03.jpg) |
| `boiler` | – | power | roadmap | texture set | small fix | Near-black polished shell, no brass. The roadmap already flags its legibility; C: brick too large | fine: dark cast iron with brass bands, no longer polished | Texture present, but brick is far out of scale | [tl2-03](sheets/tl2-03.jpg) |
| `coking_furnace` | – | power | roadmap | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-03](sheets/tl2-03.jpg) |
| `electric_turbine` | – | power | ladders | texture set | small fix | Red paint on 29% of the surface; TL2 allows up to 10% | fine | Real texture; as strong as the references or stronger | [tl2-04](sheets/tl2-04.jpg) |
| `piston_chamber` | – | power | roadmap | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `shaft_corner` | – | power | roadmap | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `shaft_cross` | – | power | roadmap | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `shaft_tee` | – | power | roadmap | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `steam_engine` | 1 | power | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `water_wheel` | – | power | ladders | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `workshop_room_electrical` | 1 | power | catalogue | texture set | small fix | Blurred chequer roof, red sign, flat teal glass; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `workshop_room_mechanical` | 1 | power | catalogue | texture set | small fix | Blurred chequer roof, flat teal glass; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `brick_retort` | – | chemistry | ladders | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-04](sheets/tl2-04.jpg) |
| `compressor_g1` | 1 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-05](sheets/tl2-05.jpg) |
| `condenser` | – | chemistry | roadmap | texture set | **needs rework** | All-over satin silver. Silver starts at TL4; TL2 is dark iron, rivets and brass. The roadmap already says repaint; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl2-05](sheets/tl2-05.jpg) |
| `contactor_g1` | 1 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-05](sheets/tl2-05.jpg) |
| `coolant_valve` | – | chemistry | roadmap | texture set | **needs rework** | Plain pale grey tank, no iron, rivets or brass. The roadmap already says repaint; B: blank textures | fine | Flatter: only 1% of its surface shows any texture | [tl2-05](sheets/tl2-05.jpg) |
| `electrolyser_g1` | 1 | chemistry | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl2-05](sheets/tl2-05.jpg) |
| `gas_storage_g1` | 1 | chemistry | catalogue | texture set | small fix | Dark shell with no visible surface, faceted base; C: brick too large | fine: dark cast iron; the facets do not show in play | Texture present, but brick is far out of scale | [tl2-05](sheets/tl2-05.jpg) |
| `liquid_filter_g1` | 1 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-05](sheets/tl2-05.jpg) |
| `liquid_storage_g1` | 1 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-05](sheets/tl2-05.jpg) |
| `particulate_filter_g1` | 1 | chemistry | catalogue | texture set | small fix | Black machine on a flat white slab; C: brick too large | fine: dark cast iron that shows its shape | Texture present, but brick is far out of scale | [tl2-05](sheets/tl2-05.jpg) |
| `process_column_g1` | 1 | chemistry | catalogue | texture set | **needs rework** | Smooth plain white dome and drums in a steel frame read as TL4 or later; B: blank textures; C: brick too large | fine | Flatter: only 14% of its surface shows any texture | [tl2-05](sheets/tl2-05.jpg) |
| `retort` | – | chemistry | ladders | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl2-06](sheets/tl2-06.jpg) |
| `settling_tank_g1` | 1 | chemistry | catalogue | colour + grain, one distance version | small fix | Safety-yellow rails; safety yellow starts at TL3 | fine: rails now bare iron | Same finish as the references | [tl2-06](sheets/tl2-06.jpg) |
| `workshop_room_chemical` | 1 | chemistry | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl2-06](sheets/tl2-06.jpg) |
| `valve_g1` | 1 | extraction | catalogue | flat colour, one distance version | small fix | Safety-yellow rails; safety yellow starts at TL3; A: no grain | fine: rails now bare iron | Same construction as the references but without their grain, streaks or roughness change | [tl2-06](sheets/tl2-06.jpg) |
| `garden_g2` | 2 | agriculture | **assumed** | texture set | fine | Right for the level | fine | Different subject (planting); detail comparable | [tl2-06](sheets/tl2-06.jpg) |
| `block_handling_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-06](sheets/tl2-06.jpg) |
| `block_processing_station_g1` | 1 | mining | catalogue | texture set, one distance version | small fix | Flat pinkish slab and grey steel frame; brick has no brick picture. The only mine module without a painted-on texture; B: blank textures | fine: brick has courses | Flatter: almost none of its surface shows any texture | [tl2-06](sheets/tl2-06.jpg) |
| `concentrate_beneficiation_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-06](sheets/tl2-06.jpg) |
| `haulage_loadout_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-06](sheets/tl2-06.jpg) |
| `mine_control_g2` | 2 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-06](sheets/tl2-06.jpg) |
| `mine_waste_handling_g1` | 1 | mining | catalogue | texture set, one distance version | small fix | Yellow rails and galvanised vessels read as TL3 or later | fine: rails and vessels now dark iron | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `ore_sorter_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `pit_development_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `quarry_development_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `quarry_wall_support_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `rehabilitation_yard_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `shaft_depth_works_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `shaft_development_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `survey_and_assay_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `tunnel_support_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-07](sheets/tl2-07.jpg) |
| `underground_ventilation_g1` | 1 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-08](sheets/tl2-08.jpg) |
| `bridge_g2` | 2 | civic | **assumed** | texture set | fine | Asphalt and yellow markings read later than TL2, but TL2 is my assumption: no level is written for bridges | fine | Weathering shows; comparable | [tl2-08](sheets/tl2-08.jpg) |
| `food_hall` | 3 | civic | roadmap | texture set | small fix | Same blurred "brick", and the same oven model repeated three times | small fix: The same oven model repeated three times; needs new models | Far softer: its texture is a blur | [tl2-08](sheets/tl2-08.jpg) |
| `improvised_kitchen` | 1 | civic | roadmap | texture set | small fix | The "fired brick" picture is a blurred tartan, not brick | fine | Far softer: its texture is a blur | [tl2-08](sheets/tl2-08.jpg) |
| `kiln` | – | civic | roadmap | texture set | small fix | The "fired brick" picture is a blurred tartan, not brick | fine | Far softer: its texture is a blur | [tl2-08](sheets/tl2-08.jpg) |
| `kitchen` | 2 | civic | roadmap | texture set | small fix | Same blurred "brick", and the same oven model repeated twice | small fix: The same oven model repeated twice; needs a new model | Far softer: its texture is a blur | [tl2-08](sheets/tl2-08.jpg) |
| `storage_g2` | 2 | civic | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl2-08](sheets/tl2-08.jpg) |
| `armoury` | – | defence | roadmap | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl2-08](sheets/tl2-08.jpg) |
| `fortification_g2` | – | defence | **assumed** | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-08](sheets/tl2-08.jpg) |
| `fortification_g2_long` | – | defence | **assumed** | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl2-08](sheets/tl2-08.jpg) |

### Tech Level 3

| Module | Grade | Industry | Level from | Files | Verdict as reviewed | Fault as reviewed | After the shared fix | Against the references | Sheet |
|---|---|---|---|---|---|---|---|---|---|
| `burner_g2` | 2 | metallurgy | catalogue | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl3-01](sheets/tl3-01.jpg) |
| `crusher_g2` | 2 | metallurgy | catalogue | texture set | small fix | Drum is good; the very large flat soot-black yard under it is not | fine: concrete yard | Real texture; as strong as the references or stronger | [tl3-01](sheets/tl3-01.jpg) |
| `furnace_g2` | 2 | metallurgy | catalogue | texture set | **needs rework** | Plain white shell on a white slab reads as TL5; TL3 is dark painted steel | fine | Real texture; as strong as the references or stronger | [tl3-01](sheets/tl3-01.jpg) |
| `injection_lance` | – | metallurgy | ladders | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl3-01](sheets/tl3-01.jpg) |
| `process_chamber_g2` | – | metallurgy | ladders | texture set | small fix | Right for the level apart from the shared fault; C: brick too large | fine | Texture present, but brick is far out of scale | [tl3-01](sheets/tl3-01.jpg) |
| `process_heat_recovery_g2` | 2 | metallurgy | catalogue | texture set | small fix | Flat grey stack and casing; C: brick too large | fine | Texture present, but brick is far out of scale | [tl3-01](sheets/tl3-01.jpg) |
| `separator_g2` | 2 | metallurgy | catalogue | texture set | **needs rework** | Plain white tank and pale steel read as TL5; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-01](sheets/tl3-01.jpg) |
| `workshop_room_forge_g2` | 2 | metallurgy | catalogue | texture set | small fix | Pale flat sheet roof and bare steel stack; B: blank textures; C: brick too large | fine: dark roof and stack | Flatter: only 21% of its surface shows any texture | [tl3-01](sheets/tl3-01.jpg) |
| `additive_works_g1` | 1 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl3-01](sheets/tl3-01.jpg) |
| `assembly_g2` | 2 | manufacturing | catalogue | texture set | small fix | Flat grey slab and frame, wood grain running across the benches; B: blank textures | fine: grain runs along the benches | Flatter: only 10% of its surface shows any texture | [tl3-01](sheets/tl3-01.jpg) |
| `flat_conveyor_g2_double` | 2 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl3-02](sheets/tl3-02.jpg) |
| `flat_conveyor_g2_single` | 2 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl3-02](sheets/tl3-02.jpg) |
| `garage_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl3-02](sheets/tl3-02.jpg) |
| `hangar_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Runway is one flat slab; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl3-02](sheets/tl3-02.jpg) |
| `joining_g3` | 3 | manufacturing | catalogue | texture set | small fix | Blown-out white slab | fine | Real texture; as strong as the references or stronger | [tl3-02](sheets/tl3-02.jpg) |
| `machine_tool_g2` | 2 | manufacturing | catalogue | texture set | **needs rework** | Navy and white shapes with no visible surface; B: blank textures | fine | Flatter: only 1% of its surface shows any texture | [tl3-02](sheets/tl3-02.jpg) |
| `maintenance_g1` | 1 | manufacturing | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl3-02](sheets/tl3-02.jpg) |
| `modern_workshop` | 3 | manufacturing | catalogue | texture set | **needs rework** | White panel walls, flat teal glass and a pale orange band read as TL5; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-02](sheets/tl3-02.jpg) |
| `press_g2` | 2 | manufacturing | catalogue | texture set | small fix | Blown-out white slab | fine | Real texture; as strong as the references or stronger | [tl3-02](sheets/tl3-02.jpg) |
| `rail_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl3-02](sheets/tl3-02.jpg) |
| `rolling_mill_g2` | 2 | manufacturing | catalogue | texture set | small fix | White stand and cabinet, navy rollers; B: blank textures; C: brick too large | fine | Flatter: only 7% of its surface shows any texture | [tl3-03](sheets/tl3-03.jpg) |
| `surface_treatment_g2` | 2 | manufacturing | catalogue | texture set | small fix | Blown-out pale slab | fine | Real texture; as strong as the references or stronger | [tl3-03](sheets/tl3-03.jpg) |
| `textiles_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl3-03](sheets/tl3-03.jpg) |
| `workshop_room_tools_g2` | 2 | manufacturing | catalogue | texture set | **needs rework** | Plain white cabin reads as TL5, not 1880–1940; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-03](sheets/tl3-03.jpg) |
| `generator_g2` | 2 | power | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-03](sheets/tl3-03.jpg) |
| `heat_battery_g1` | 1 | power | catalogue | texture set | small fix | White vessel; the red drum is right; B: blank textures; C: brick too large | fine | Flatter: only 12% of its surface shows any texture | [tl3-03](sheets/tl3-03.jpg) |
| `hydro_turbine` | 2 | power | catalogue | texture set | **needs rework** | Pure white casing on brick piers; TL3 is dark painted steel | fine | Real texture; as strong as the references or stronger | [tl3-03](sheets/tl3-03.jpg) |
| `steam_turbine` | 2 | power | catalogue | texture set | **needs rework** | Pure white casings read as TL5 | fine | Real texture; as strong as the references or stronger | [tl3-03](sheets/tl3-03.jpg) |
| `transmission_g2` | 2 | power | catalogue | texture set | small fix | Near-black with bright red guards; the black hides all shape; B: blank textures; C: brick too large | fine | Flatter: only 7% of its surface shows any texture | [tl3-03](sheets/tl3-03.jpg) |
| `transmission_g2_corner` | 2 | power | catalogue | texture set | small fix | Near-black with bright red guards; the black hides all shape; B: blank textures; C: brick too large | fine | Flatter: only 7% of its surface shows any texture | [tl3-03](sheets/tl3-03.jpg) |
| `transmission_g2_cross` | 2 | power | catalogue | texture set | small fix | Near-black with bright red guards; the black hides all shape; B: blank textures; C: brick too large | fine | Flatter: only 9% of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `transmission_g2_tee` | 2 | power | catalogue | texture set | small fix | Near-black with bright red guards; the black hides all shape; B: blank textures; C: brick too large | fine | Flatter: only 8% of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `compressor_g2` | 2 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 1% of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `contactor_g2` | 2 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `electrolyser_g2` | 2 | chemistry | catalogue | texture set | fine | Right for the level | fine | Real texture; as strong as the references or stronger | [tl3-04](sheets/tl3-04.jpg) |
| `fractionating_tray_g1` | 1 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `gas_reactor_g1` | 1 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 15% of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `gas_storage_g2` | 2 | chemistry | catalogue | texture set | small fix | White faceted lid; C: brick too large | fine: steel lid; the facets do not show in play | Texture present, but brick is far out of scale | [tl3-04](sheets/tl3-04.jpg) |
| `liquid_filter_g2` | 2 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 17% of its surface shows any texture | [tl3-04](sheets/tl3-04.jpg) |
| `mixer_g1` | 1 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl3-04](sheets/tl3-04.jpg) |
| `particulate_filter_g2` | 2 | chemistry | catalogue | texture set | small fix | White cyclones and pipework read later than TL3; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl3-05](sheets/tl3-05.jpg) |
| `hot_water_pipe` | – | extraction | **assumed** | model, three distance versions | **needs rework** | Plain peach cylinder on pale green blocks, built in code, no model, no texture | **fine**: Copper with iron flanges, installed | Far below: no detail of any kind | [tl3-05](sheets/tl3-05.jpg) |
| `hot_water_pipe_elbow` | – | extraction | **assumed** | model, three distance versions | **needs rework** | Plain peach cylinder on pale green blocks, built in code, no model, no texture | **fine**: Copper with iron flanges, installed | Far below: no detail of any kind | [tl3-05](sheets/tl3-05.jpg) |
| `oil_g1` | 1 | extraction | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl3-05](sheets/tl3-05.jpg) |
| `waste_g1` | 1 | extraction | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl3-05](sheets/tl3-05.jpg) |
| `water_g1` | 1 | extraction | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl3-05](sheets/tl3-05.jpg) |
| `water_pipe` | – | extraction | **assumed** | model, three distance versions | **needs rework** | Plain coloured cylinders built in code, no model, no texture | **fine**: Copper with iron flanges, installed | Far below: no detail of any kind | [tl3-05](sheets/tl3-05.jpg) |
| `water_pipe_elbow` | – | extraction | **assumed** | model, three distance versions | **needs rework** | Plain coloured cylinders built in code, no model, no texture | **fine**: Copper with iron flanges, installed | Far below: no detail of any kind | [tl3-05](sheets/tl3-05.jpg) |
| `concentrate_beneficiation_g2` | 2 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl3-05](sheets/tl3-05.jpg) |
| `mine_control_g3` | 3 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl3-05](sheets/tl3-05.jpg) |
| `ore_sorter_g2` | 2 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl3-06](sheets/tl3-06.jpg) |
| `survey_and_assay_g2` | 2 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl3-06](sheets/tl3-06.jpg) |
| `bridge_g3` | 3 | civic | **assumed** | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl3-06](sheets/tl3-06.jpg) |
| `medical_station_g2` | 2 | civic | ladders | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl3-06](sheets/tl3-06.jpg) |
| `public_toilets` | 2 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl3-06](sheets/tl3-06.jpg) |
| `pump_g2` | 2 | civic | catalogue | texture set | **needs rework** | 76% of its pixels are near-black; it reads as a silhouette; B: blank textures | fine | Flatter: only 5% of its surface shows any texture | [tl3-06](sheets/tl3-06.jpg) |
| `watchtower_g2` | 2 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl3-06](sheets/tl3-06.jpg) |
| `workshop_room_computer` | 1 | civic | catalogue | texture set | **needs rework** | Plain white cabin with green screens reads as TL5; almost the same model as the TL5 workshop_room_hpc; B: blank textures | fine: verdict corrected, dark green with two fans against the pale four-fan hpc | Flatter: almost none of its surface shows any texture | [tl3-06](sheets/tl3-06.jpg) |
| `armoury_g2` | – | defence | **assumed** | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl3-06](sheets/tl3-06.jpg) |

### Tech Level 4

| Module | Grade | Industry | Level from | Files | Verdict as reviewed | Fault as reviewed | After the shared fix | Against the references | Sheet |
|---|---|---|---|---|---|---|---|---|---|
| `burner_g3` | 3 | metallurgy | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-01](sheets/tl4-01.jpg) |
| `carbon_feeder_g2` | 2 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-01](sheets/tl4-01.jpg) |
| `casting_mould_g2` | 2 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: only 7% of its surface shows any texture | [tl4-01](sheets/tl4-01.jpg) |
| `cooling_g2` | 2 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-01](sheets/tl4-01.jpg) |
| `electric_injection_lance` | – | metallurgy | ladders | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-01](sheets/tl4-01.jpg) |
| `exhaust_chimneys` | – | metallurgy | roadmap | texture set | small fix | No bands, seams or soot; B: blank textures | fine: painted bands added | Flatter: only 4% of its surface shows any texture | [tl4-01](sheets/tl4-01.jpg) |
| `furnace_g3` | 3 | metallurgy | catalogue | texture set | small fix | No industry blue | fine | Texture shows; comparable | [tl4-01](sheets/tl4-01.jpg) |
| `process_chamber_g3` | – | metallurgy | ladders | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-01](sheets/tl4-01.jpg) |
| `separator_g3` | 3 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-01](sheets/tl4-01.jpg) |
| `ventilation_g2` | 2 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: only 16% of its surface shows any texture | [tl4-01](sheets/tl4-01.jpg) |
| `additive_works_g2` | 2 | manufacturing | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 19% of its surface shows any texture | [tl4-02](sheets/tl4-02.jpg) |
| `assembly_g3` | 3 | manufacturing | catalogue | texture set | small fix | Flat grey slab, little industry orange; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-02](sheets/tl4-02.jpg) |
| `cleanroom_g1` | 1 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 8% of its surface shows any texture | [tl4-02](sheets/tl4-02.jpg) |
| `drawing_extrusion_g2` | 2 | manufacturing | catalogue | texture set | **needs rework** | Rust-brown iron all over reads as TL2; no safety yellow. TL4 is painted steel | fine: pale steel, yellow crane beam and guide | Texture shows; comparable | [tl4-02](sheets/tl4-02.jpg) |
| `flat_conveyor_g3_double` | 3 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-02](sheets/tl4-02.jpg) |
| `flat_conveyor_g3_single` | 3 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-02](sheets/tl4-02.jpg) |
| `garage_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl4-02](sheets/tl4-02.jpg) |
| `leather_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl4-02](sheets/tl4-02.jpg) |
| `machine_tool_g3` | 3 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 24% of its surface shows any texture | [tl4-02](sheets/tl4-02.jpg) |
| `maintenance_g2` | 2 | manufacturing | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-02](sheets/tl4-02.jpg) |
| `marine_g1` | 1 | manufacturing | catalogue | flat colour, one distance version | small fix | Container colours are very bright and flat; A: no grain | fine: containers faded and worn | Same construction as the references but without their grain, streaks or roughness change | [tl4-03](sheets/tl4-03.jpg) |
| `paper_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl4-03](sheets/tl4-03.jpg) |
| `press_g3` | 3 | manufacturing | catalogue | texture set | small fix | Blown-out white slab against black machines | fine | Texture shows; comparable | [tl4-03](sheets/tl4-03.jpg) |
| `surface_treatment_g3` | 3 | manufacturing | catalogue | texture set | small fix | Blown-out pale slab | fine | Texture shows; comparable | [tl4-03](sheets/tl4-03.jpg) |
| `boiler_g2` | 2 | power | catalogue | texture set | small fix | No accent colour, no safety yellow; B: blank textures | fine: one yellow handrail added | Flatter: only 19% of its surface shows any texture | [tl4-03](sheets/tl4-03.jpg) |
| `dam_4x2` | 1 | power | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-03](sheets/tl4-03.jpg) |
| `gas_turbine_g1` | 1 | power | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-03](sheets/tl4-03.jpg) |
| `generator_g3` | 3 | power | catalogue | texture set | small fix | No industry red; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-03](sheets/tl4-03.jpg) |
| `heat_battery_g2` | 2 | power | catalogue | texture set | fine | Plain white top; otherwise right; B: blank textures | fine | Flatter: only 9% of its surface shows any texture | [tl4-03](sheets/tl4-03.jpg) |
| `heat_battery_g3` | 3 | power | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 12% of its surface shows any texture | [tl4-03](sheets/tl4-03.jpg) |
| `kaplan_turbine` | 3 | power | catalogue | texture set | small fix | Mirror-navy casing, no accent colour, no safety yellow; B: blank textures | fine: yellow rails | Flatter: almost none of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `transformer_g1` | 1 | power | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `transmission_g3` | 3 | power | catalogue | texture set | small fix | Near-black with bright red guards; average brightness .25; B: blank textures | fine | Flatter: only 4% of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `transmission_g3_corner` | 3 | power | catalogue | texture set | small fix | Near-black; average brightness .22; B: blank textures | fine | Flatter: only 19% of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `transmission_g3_cross` | 3 | power | catalogue | texture set | small fix | Near-black; average brightness .21; B: blank textures | fine | Flatter: only 16% of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `transmission_g3_tee` | 3 | power | catalogue | texture set | small fix | Near-black; average brightness .21, the darkest module in the game; B: blank textures | fine | Flatter: only 16% of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `workshop_room_electrical_g2` | 2 | power | catalogue | texture set | small fix | Flat teal glass, no accent colour; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `workshop_room_mechanical_g2` | 2 | power | catalogue | texture set | small fix | Flat teal glass, no accent colour; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `compressor_g3` | 3 | chemistry | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine: tall receiver now blue (the owner's exception) | Flatter: almost none of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `condenser_g2` | 2 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: only 4% of its surface shows any texture | [tl4-04](sheets/tl4-04.jpg) |
| `contactor_g3` | 3 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine: access rails now plain steel, teal alone names the tower | Flatter: almost none of its surface shows any texture | [tl4-05](sheets/tl4-05.jpg) |
| `coolant_tank_g3` | 3 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-05](sheets/tl4-05.jpg) |
| `flow_heater_g1` | 1 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-05](sheets/tl4-05.jpg) |
| `fractionating_tray_g2` | 2 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-05](sheets/tl4-05.jpg) |
| `fractionating_tray_g3` | 3 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-05](sheets/tl4-05.jpg) |
| `gas_reactor_g2` | 2 | chemistry | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-05](sheets/tl4-05.jpg) |
| `gas_reactor_g3` | 3 | chemistry | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 11% of its surface shows any texture | [tl4-05](sheets/tl4-05.jpg) |
| `gas_storage_g3` | 3 | chemistry | catalogue | texture set | small fix | Mirror-polished spheres; thin red pipework is the only colour; B: blank textures | fine: brushed spheres | Flatter: only 16% of its surface shows any texture | [tl4-05](sheets/tl4-05.jpg) |
| `granulator_g1` | 1 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-05](sheets/tl4-05.jpg) |
| `heat_exchanger_g1` | 1 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-05](sheets/tl4-05.jpg) |
| `liquid_filter_g3` | 3 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: only 12% of its surface shows any texture | [tl4-06](sheets/tl4-06.jpg) |
| `liquid_storage_g2` | 2 | chemistry | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-06](sheets/tl4-06.jpg) |
| `particulate_filter_g3` | 3 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-06](sheets/tl4-06.jpg) |
| `process_column_g2` | 2 | chemistry | catalogue | texture set | small fix | No accent colour, no safety yellow. Hard to tell from G1 and G3; B: blank textures | fine: yellow top rails | Flatter: almost none of its surface shows any texture | [tl4-06](sheets/tl4-06.jpg) |
| `settling_tank_g2` | 2 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-06](sheets/tl4-06.jpg) |
| `workshop_room_chemical_g2` | 2 | chemistry | catalogue | texture set | small fix | Flat teal glass, no accent colour; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl4-06](sheets/tl4-06.jpg) |
| `oil_g2` | 2 | extraction | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-06](sheets/tl4-06.jpg) |
| `water_g2` | 2 | extraction | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl4-06](sheets/tl4-06.jpg) |
| `garden_g3` | 3 | agriculture | **assumed** | texture set | fine | Right for the level | fine | Different subject (planting); detail comparable | [tl4-06](sheets/tl4-06.jpg) |
| `industrial_farm_g1` | 1 | agriculture | catalogue | flat colour, one distance version | small fix | Crop field is one repeated wave in one yellow; A: no grain | fine: crop varies in patches and height | Same construction as the references but without their grain, streaks or roughness change | [tl4-06](sheets/tl4-06.jpg) |
| `concentrate_beneficiation_g3` | 3 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl4-07](sheets/tl4-07.jpg) |
| `ore_sorter_g3` | 3 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl4-07](sheets/tl4-07.jpg) |
| `survey_and_assay_g3` | 3 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl4-07](sheets/tl4-07.jpg) |
| `apartment_g1` | – | civic | **assumed** | texture set, one distance version | fine | Level assumed. By far the most decayed finish in the game; keep only if it is meant as a ruin | fine | Weathering shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `bridge_g4` | 4 | civic | **assumed** | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `frozen_storage_g1` | 1 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `medical_station_g3` | 3 | civic | ladders | texture set | fine | Rooftop fans are five-sided discs up close | fine | Weathering shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `public_toilets_g3` | 3 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `storage_g3` | 3 | civic | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `watchtower_g3` | 3 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl4-07](sheets/tl4-07.jpg) |
| `armoury_g3` | – | defence | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl4-08](sheets/tl4-08.jpg) |
| `fortification_g3` | – | defence | **assumed** | texture set, one distance version | fine | Right for the level | fine | Weathering shows; comparable | [tl4-08](sheets/tl4-08.jpg) |
| `fortification_g3_tower` | – | defence | **assumed** | texture set, one distance version | fine | Right for the level | fine | Weathering shows; comparable | [tl4-08](sheets/tl4-08.jpg) |
| `trap_g2` | 2 | defence | **assumed** | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl4-08](sheets/tl4-08.jpg) |

### Tech Level 5

| Module | Grade | Industry | Level from | Files | Verdict as reviewed | Fault as reviewed | After the shared fix | Against the references | Sheet |
|---|---|---|---|---|---|---|---|---|---|
| `burner_g4` | 4 | metallurgy | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 16% of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `casting_mould_g3` | 3 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: only 6% of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `process_chamber_g4` | – | metallurgy | ladders | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-01](sheets/tl5-01.jpg) |
| `separator_g4` | 4 | metallurgy | catalogue | texture set | small fix | Olive steel, no industry blue; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `ventilation_g3` | 3 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: only 6% of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `workshop_room_forge_g3` | 3 | metallurgy | catalogue | texture set | small fix | No industry blue; B: blank textures | fine | Flatter: only 4% of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `additive_works_g3` | 3 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 5% of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `additive_works_g4` | 4 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 8% of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `advanced_workshop_g4` | 4 | manufacturing | catalogue | texture set | small fix | Pale orange band and flat teal glass; no LED strip; B: blank textures | fine: LED strip added | Flatter: almost none of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `assembly_g4` | 4 | manufacturing | catalogue | texture set | small fix | Little industry orange; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-01](sheets/tl5-01.jpg) |
| `cleanroom_g2` | 2 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 7% of its surface shows any texture | [tl5-02](sheets/tl5-02.jpg) |
| `cleanroom_g3` | 3 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 7% of its surface shows any texture | [tl5-02](sheets/tl5-02.jpg) |
| `cleanroom_g4` | 4 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 6% of its surface shows any texture | [tl5-02](sheets/tl5-02.jpg) |
| `data_centre_g1` | 1 | manufacturing | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl5-02](sheets/tl5-02.jpg) |
| `drawing_extrusion_g3` | 3 | manufacturing | catalogue | texture set | small fix | Rust-brown press frame among clean TL5 cells; far view loses its guards | fine: pale press frame; guards stay at distance | Texture shows; comparable | [tl5-02](sheets/tl5-02.jpg) |
| `flat_conveyor_g4_double` | 4 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-02](sheets/tl5-02.jpg) |
| `flat_conveyor_g4_single` | 4 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-02](sheets/tl5-02.jpg) |
| `garage_g3` | 3 | manufacturing | catalogue | flat colour, one distance version | small fix | Brown timber cladding on a TL5 building; A: no grain | fine: verdict corrected, the walls are grey panels; only a crate and door are wood | Same construction as the references but without their grain, streaks or roughness change | [tl5-02](sheets/tl5-02.jpg) |
| `hangar_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Runway is one flat slab; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl5-02](sheets/tl5-02.jpg) |
| `insulation_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl5-02](sheets/tl5-02.jpg) |
| `joining_g4` | 4 | manufacturing | catalogue | texture set | small fix | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 14% of its surface shows any texture | [tl5-03](sheets/tl5-03.jpg) |
| `machine_tool_g4` | 4 | manufacturing | catalogue | texture set | small fix | Little industry orange; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-03](sheets/tl5-03.jpg) |
| `maintenance_g3` | 3 | manufacturing | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl5-03](sheets/tl5-03.jpg) |
| `press_g4` | 4 | manufacturing | catalogue | texture set | small fix | Blown-out white slab; B: blank textures | fine | Flatter: only 22% of its surface shows any texture | [tl5-03](sheets/tl5-03.jpg) |
| `rail_g2` | 2 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl5-03](sheets/tl5-03.jpg) |
| `rolling_mill_g3` | 3 | manufacturing | catalogue | texture set | small fix | No industry orange, no LED strip; B: blank textures | fine: LED strip added | Flatter: almost none of its surface shows any texture | [tl5-03](sheets/tl5-03.jpg) |
| `surface_treatment_g4` | 4 | manufacturing | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-03](sheets/tl5-03.jpg) |
| `textiles_g3` | 3 | manufacturing | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl5-03](sheets/tl5-03.jpg) |
| `gas_turbine_g2` | 2 | power | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-03](sheets/tl5-03.jpg) |
| `generator_g4` | 4 | power | catalogue | texture set | small fix | No industry red; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-03](sheets/tl5-03.jpg) |
| `generator_g5` | 5 | power | catalogue | texture set | small fix | No industry red; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `generator_g6` | 6 | power | catalogue | texture set | small fix | No industry red; hard to tell from G5; B: blank textures | fine: verdict corrected, the gantry crane tells it from G5 | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `heat_battery_g4` | 4 | power | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 3% of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `supercritical_co2_turbine` | 3 | power | catalogue | texture set | small fix | Mirror-navy casing, no industry red, no LED strip; B: blank textures | fine: LED strip added | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `supercritical_turbine` | 3 | power | catalogue | texture set | small fix | No industry red, no LED strip; B: blank textures | fine: LED strip added | Flatter: only 13% of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `transformer_g2` | 2 | power | catalogue | texture set | small fix | Flat red over most of the sides; no LED strip; B: blank textures | fine: LED strip added | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `alloy_retort` | – | chemistry | ladders | texture set | **needs rework** | Rusty iron legs on brick piers read as TL2; TL5 is stainless, cabinets and LED strips; C: brick too large | fine: pale steel on a concrete yard, LED strips added | Texture present, but brick is far out of scale | [tl5-04](sheets/tl5-04.jpg) |
| `compressor_g4` | 4 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `condenser_g3` | 3 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `contactor_g4` | 4 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine: access rails now plain steel (the owner's exception) | Flatter: almost none of its surface shows any texture | [tl5-04](sheets/tl5-04.jpg) |
| `coolant_tank_g4` | 4 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-05](sheets/tl5-05.jpg) |
| `electrolyser_g3` | 3 | chemistry | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-05](sheets/tl5-05.jpg) |
| `fractionating_tray_g4` | 4 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-05](sheets/tl5-05.jpg) |
| `liquid_filter_g4` | 4 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-05](sheets/tl5-05.jpg) |
| `liquid_reactor_g1` | 1 | chemistry | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-05](sheets/tl5-05.jpg) |
| `liquid_storage_g3` | 3 | chemistry | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-05](sheets/tl5-05.jpg) |
| `mixer_g2` | 2 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl5-05](sheets/tl5-05.jpg) |
| `particulate_filter_g4` | 4 | chemistry | catalogue | texture set | small fix | No accent colour besides yellow; B: blank textures | fine | Flatter: only 1% of its surface shows any texture | [tl5-05](sheets/tl5-05.jpg) |
| `process_column_g3` | 3 | chemistry | catalogue | texture set | small fix | Mirror dome, no accent colour; B: blank textures | fine: brushed dome | Flatter: almost none of its surface shows any texture | [tl5-05](sheets/tl5-05.jpg) |
| `valve_g2` | 2 | extraction | catalogue | flat colour, one distance version | small fix | Right for the level apart from the shared fault; A: no grain | fine | Same construction as the references but without their grain, streaks or roughness change | [tl5-05](sheets/tl5-05.jpg) |
| `waste_g2` | 2 | extraction | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl5-06](sheets/tl5-06.jpg) |
| `garden_g4` | 4 | agriculture | **assumed** | texture set | fine | Right for the level | fine | Different subject (planting); detail comparable | [tl5-06](sheets/tl5-06.jpg) |
| `industrial_farm_g2` | 2 | agriculture | catalogue | flat colour, one distance version | small fix | Crop field is one repeated wave in one yellow; A: no grain | fine: crop varies in patches and height | Same construction as the references but without their grain, streaks or roughness change | [tl5-06](sheets/tl5-06.jpg) |
| `mine_control_g4` | 4 | mining | catalogue | texture set, one distance version | fine | Right for the level | fine | Heavier wear and more texture than the references | [tl5-06](sheets/tl5-06.jpg) |
| `frozen_storage_g2` | 2 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl5-06](sheets/tl5-06.jpg) |
| `pump_g3` | 3 | civic | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: only 11% of its surface shows any texture | [tl5-06](sheets/tl5-06.jpg) |
| `storage_g4` | 4 | civic | catalogue | texture set | fine | Right for the level | fine | Texture shows; comparable | [tl5-06](sheets/tl5-06.jpg) |
| `watchtower_g4` | 4 | civic | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl5-06](sheets/tl5-06.jpg) |
| `workshop_room_hpc` | 2 | civic | catalogue | texture set | fine | Right for the level apart from the shared fault; B: blank textures | fine | Flatter: almost none of its surface shows any texture | [tl5-06](sheets/tl5-06.jpg) |
| `armoury_g4` | – | defence | catalogue | texture set | fine | Right for the level | fine | Weathering shows; comparable | [tl5-06](sheets/tl5-06.jpg) |
| `fortification_g4` | – | defence | **assumed** | texture set, one distance version | fine | Right for the level | fine | Weathering shows; comparable | [tl5-07](sheets/tl5-07.jpg) |
| `fortification_g4_tower` | – | defence | **assumed** | texture set, one distance version | fine | Right for the level | fine | Weathering shows; comparable | [tl5-07](sheets/tl5-07.jpg) |

### Tech Level 6

| Module | Grade | Industry | Level from | Files | Verdict as reviewed | Fault as reviewed | After the shared fix | Against the references | Sheet |
|---|---|---|---|---|---|---|---|---|---|
| `flow_heater_g2` | 2 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl6-01](sheets/tl6-01.jpg) |
| `granulator_g2` | 2 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl6-01](sheets/tl6-01.jpg) |
| `heat_exchanger_g2` | 2 | chemistry | catalogue | colour + grain, one distance version | fine | Right for the level | fine | Same finish as the references | [tl6-01](sheets/tl6-01.jpg) |
