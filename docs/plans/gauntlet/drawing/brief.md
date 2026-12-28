# Drawing & Extrusion, grades 1 to 3: brief for the builder

![Free drafts, front and rear](draft.jpg)

Picked on 28 December, when the owner asked for one more petrochemical or manufacturing module; it is both. The owner approved the second draft on 28 December ("New draft approved"). They approved building from the three mockups the same day ("Yes build them"). **Build to the mockups** `docs/plans/drawing-g1..3-mockup.jpg` for finish and detail, to the draft `docs/plans/drawing_draft.py` for places and sizes. Where they differ, the draft wins unless this page says otherwise.

**What the owner asked for:** "make the harp and drums of wire more prominent. Let them get taller by 75pc. Give the harp support by making the main machine taller. And add a heating resistor at g1 with a visible shape to show how iron and plastic are melted."

**Files.** `tools/blender/drawing_plant_builder.py` with `_g2`, `_g3` wrappers, on `plant_kit.py`; models `assets/buildings/drawing_plant/drawing_g1..3.glb`; motion `scripts/drawing_plant_model.gd`; notes in `build.md` here. Do not touch the shared kit.

**Plot:** 16 x 10 m for all grades, as Assembly and Machine Tool (today 12 x 6). Stock comes in at the west end of the back edge and goods leave at the east end, 0.8 m high, so that one belt serves all three machines in a row.

| | G1, Tech Level 2 | G2, Tech Level 4 | G3, Tech Level 5 |
|---|---|---|---|
| Height | 8.8 m | 16.4 m | 23.9 m |
| Drums, 2 m tall, at the front | four, odd old paints, iron wire | five, copper wire, guards with clear panes | six, copper wire, glass gallery |
| Harp, centre x 13.35 at G1, 14.1 after | old mine wheel on a timber headframe, six iron strands | ten copper strands, wheels 2.8 and 2.3 m | twelve strands, wheels 3.1 and 2.5 m |
| What holds the harp | the drive house, by two beams | the pump house that stands on the press cylinder | the extruder tower, 12.6 m |
| Main machine | 9 m draw bench with chain, gear and motor | extrusion press with four rods, billet oven | the press behind one great window, no people |
| Plastic | home-made extruder, bath tub | steel hopper, open trough | closed, silo |
| Adds, and what needs it | wire from iron; pipe from iron, lead, ceramics and brick; window frames; salvaged plastic at half speed | pipe from steel and copper; copper and stranded wire; frames with a thermal break | rubber extruder and curing pipe: insulated wire; fine dies: precision cable, special pipe |

**The coils of G1** (the owner's own idea, so they must read at the game's normal distance): thick wire wound in an open spiral, glowing, between two fire-clay rings. The larger heats the iron rod before the die, the smaller sits round the extruder's pipe. An old transformer feeds both over bare copper bars.

**Moves:** the drums, the harp's wheels, at G1 the gear and the carriage on its chain, at G2 the ram, at G3 the reel, the robot and the fan. Glass is really clear.

**True to life.** Rod is pulled through dies, each drum a little faster than the one before. An extrusion press pushes a hot billet through a die with a ram between four tie rods. Wire stores with moving wheels keep the line tight while a reel is changed. Rubber-covered cable is cured in a long pipe that hangs in a curve from a high platform (a catenary line); it is meant to slope, so it is no pipe off the grid. The coil is warm drawing: it softens the rod, it does not melt it; only the plastic melts.

## Where the mockups are wrong

- Workers stand in every one: no people in the models.
- G1: the left hoist carries two trolleys; build one, clear of the hot coil. The rear hoist post must stay clear of the drive house ladder.
- G2: the wire from the last drum ends in the air beside the harp; it runs to the lower wheel.
- G3: the plate glass of the drum gallery is bluish; make it clearer.
- G2's harp has no way up for a fitter: its upper wheel comes down for repair, say so in the notes. G3's tower is plain on its east side: give it louvres and a hatch.

## Checks before you hand over

`--audit` without an open pipe end, `collisions.py`, three detail levels, drums and wheels free of everything while they turn, wire strands that stay visible in the middle and far versions, pictures front and rear, close ones of coil, drum, harp wheel, press and every pipe joint. Then model and mockup side by side, compared shape by shape.

**When installed:** the plot grows, ports move to the back edge, G1's shaft port gives way to its own motor, and salvaged plastic comes in (see the README). Nothing is taken away from today's recipes.
