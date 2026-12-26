# Industrial cores · 40 × 120 m

[Open the gallery](index.html) to compare the five full-scale cores to their new concepts. The earlier studies remain in the [compact gallery](compact.html) with [their own notes](compact.md). Each new review folder contains the generation brief, the full concept, the independent concept assessment and a separate model review. The final review paragraph follows the original findings.

| Core | Height | Equipment | Editable study |
|---|---:|---|---|
| Polymer Works | 51.65 m | Twelve Ø10.24 m tanks in four ranks and four loops | [Source](../../../../art_source/industrial_cores/large/polymer/polymer.blend) |
| Petroleum Refinery | 59.23 m | Two Ø12 m towers with 52 m dome tops, three smaller columns, six spheres, receiver skids, air coolers, heaters and utility hall | [Source](../../../../art_source/industrial_cores/large/refinery/refinery.blend) |
| Petrochemical Plant | 45.37 m | Four box furnaces, compressors and gas treatment trains | [Source](../../../../art_source/industrial_cores/large/cracker/cracker.blend) |
| Chemical Plant | 23.11 m | Fifteen agitated kettles, thirty dosing cones, three presses and three scrubbers | [Source](../../../../art_source/industrial_cores/large/chemical/chemical.blend) |
| Metal Refinery · TL3 | 21.08 m | Three crucibles with a shared molten-metal channel, wet cells and glazed tankhouse | [Source](../../../../art_source/industrial_cores/large/metals/metals.blend) |

## Polymer Works equipment review

[Review thirteen views](large/polymer/pass.html), including a cutaway of the circulation pump supports. The first 40 × 120 m source scene and its renders are preserved in the [first model folder](../../../../art_source/industrial_cores/large/polymer/first/). The revised study has 672 recessed panes. The saved-model check also compares the four pump frames against their circulation assemblies for mesh intersections.

The [dispatch review](large/polymer/pass.html#dock) compares the last shutter design with the twin docks. [Vehicle fit](large/polymer/pass.html#loading) shows both bays occupied. Both roof pitches, dispatch points and raised deck heights are verified in the saved model checks. The two vehicles and the approach beyond the boundary appear in the review render only.

### Installed in Godot

Polymer Works G1 is in Chemistry at TL4. The provisional construction bill uses 48 concrete blocks, 24 steel, 16 vessels, 40 piping, 8 motors and 6 moving parts. It needs 120 construction hours and has four worker slots. Its ten integrated production orders inherit the inputs, catalysts and outputs of the original modular lines. Recycling remains at the waste plant. The original modular recipes still work.

The [game model](../../../../art_source/industrial_cores/large/polymer/godot.png) has six working fans. Finished plastics are available for collection at the [rear bays](../../../../art_source/industrial_cores/large/polymer/godot-dock.png). Leave clear ground behind them. The bulk and liquid ports match the dispatch markers. The ten recipes do not route product automatically through a belt or pipe network.

## Petroleum Refinery equipment review

[Compare the mockup and 15 paired views](large/refinery/pass.html). The revised study preserves the original site and the two 12 m main columns. Three independent section reviews and a pipework pass cover the revised materials, access and supports. Petroleum Refinery G1 is installed in Chemistry at TL4. The [Godot model](../../../../art_source/industrial_cores/large/refinery/godot.png) shares a single guard mesh across 27 independently driven fans. Access is at the [front control house](../../../../art_source/industrial_cores/large/refinery/godot-yard.png). The provisional bill uses 48 concrete blocks, 32 steel, 20 vessels, 56 piping, 8 motors and 6 moving parts. It has four worker slots and takes 144 construction hours. Its [13 orders](large/paths.html#refinery) share the original recipe IDs and send products to normal graded stock.

## Petrochemical Plant equipment review

[Review 16 views](large/cracker/pass.html) of the furnace trains, gas treatment, heat exchange and compression equipment. The [15 installed routes](large/paths.html#cracker) use existing catalogue recipes. Run `python3 tools/review_oil_routes.py` to refresh the comparison. The [game model](../../../../art_source/industrial_cores/large/cracker/godot.png) has 16 cooler fans. The [front yard](../../../../art_source/industrial_cores/large/cracker/godot-heaters.png) serves the compressors and furnaces. Eleven orders share their original recipe IDs. Four integrated orders handle their linked processes internally and preserve the modular alternatives. The provisional TL4 G1 building has four workers and 144 construction hours. It requires 48 concrete blocks, 32 steel, 18 vessels, 56 piping, 10 motors, 6 moving parts and 16 bricks.

## Chemical Plant equipment review

[Review 18 views](large/chemical/pass.html) including the [four flat terraces](large/chemical/pass.html#terraces), [front pipes](large/chemical/pass.html#feeds) and [rear wall](large/chemical/pass.html#rearfeeds). Each terrace rises 5.20 m and steps back 12.71 m. Process connections are limited to the ground floor. Chemical Plant G1 is installed with [37 recipes](large/paths.html#chemical). See the [game model](../../../../art_source/industrial_cores/large/chemical/godot.png) and [terraces](../../../../art_source/industrial_cores/large/chemical/godot-terraces.png).

## Metal Refinery equipment review

[Compare 19 views](large/metals/pass.html) covering the [molten-metal channel](large/metals/pass.html#channel), the [copper lift](large/metals/pass.html#lift), [roof lights](large/metals/pass.html#roof), [furnace hoods](large/metals/pass.html#hot) and [silos](large/metals/pass.html#silos). The [model review](large/metals/model-review.md) records the measured clearances and differences from the concept. [Installed in Metallurgy](../../../../art_source/industrial_cores/large/metals/godot.png) with [47 casting recipes and 94 attachment recipes](large/paths.html#metals). The [molten channel](../../../../art_source/industrial_cores/large/metals/godot-channel.png) lights up with production.

## Installed grades

Both grades of all five cores run the same [125 orders](large/paths.html). G1 is TL3 for the Metal Refinery and TL4 for the others. G2 is TL5+ and processes the same batches at 2× speed. The two grades share geometry, worker capacity and a footprint. The provisional G2 bill and build time use 1.5× the G1 values rounded up, with one assigned construction equipment unit. The [parallel production proposal](parallel-production.md) describes a separate design for multiple simultaneous jobs.

## Site and grade convention

Every grade reserves the same 20 × 60 game tiles with a core height limit of 60 m. Four roofed 4 × 6 m manifolds sit just inside the pad. Their outer flange centres use X ±20 m and Y ±30 m relative to the core centre. Each manifold has five capped flanges except the Metal Refinery’s front-right station, where a molten-metal channel replaces the centre pipe. The single station marker identifies its centre. These are visual interfaces awaiting a transport and routing specification.

The 120 m square allows 40 × 60 m per bay. Retaining four 40 × 80 m attachments in two rows requires at least 120 × 160 m. The studies place no attachments, reserve a 40 m height limit for future ones and leave their final geometry open.

The large petroleum plant includes its own main towers. The game’s modular process column and existing production chains are unchanged. The metal refinery combines a shared shell, a copper line and thermal equipment. Its internal assemblies can be edited for another metal. It does not switch equipment in gameplay.

## Reproduction

Run from the worktree root. Change the key to polymer, refinery, cracker, chemical or metals. The first command regenerates that study and four camera views. Preserve manual edits before rebuilding. The second command reopens all five saved models without changing them. The third renders the equipment views and a temporary vehicle fit preview from the saved Polymer Works model. The preview imports both game vehicles at original scale. The remaining commands rebuild the three game assets and render all three remaining sets of inspection views.

```sh
blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- polymer
blender -b --factory-startup -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py
blender -b art_source/industrial_cores/large/polymer/polymer.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/polymer_views.py
blender -b art_source/industrial_cores/large/polymer/polymer.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
blender -b art_source/industrial_cores/large/refinery/refinery.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
blender -b art_source/industrial_cores/large/cracker/cracker.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/cracker_views.py
blender -b art_source/industrial_cores/large/cracker/cracker.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
blender -b art_source/industrial_cores/large/chemical/chemical.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/chemical_views.py
blender -b art_source/industrial_cores/large/metals/metals.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/metals_views.py
blender -b art_source/industrial_cores/large/refinery/refinery.blend -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/refinery_views.py
```

The saved-scene checks cover bounds, station dimensions, flange centres, key equipment and the centre of every recessed pane. They do not simulate internal flow, test every clearance or certify engineering safety. All five cores are installed at G1 and G2. Run `godot --headless --path . --script res://tests/petroleum_refinery_test.gd` to check both grades of the refineries, petrochemical and chemical plants, fan controls and placement. Run `godot --headless --path . --script res://tests/polymer_works_test.gd` after import to verify its production, fan controls, port alignment and vehicle collection.
