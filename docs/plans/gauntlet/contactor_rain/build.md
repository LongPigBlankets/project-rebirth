# Contactor as a glass rain tower: the build

Models `assets/buildings/contactor_rain_plant/contactor_rain_g1.glb` to `_g4.glb`, builder `tools/blender/contactor_rain_builder.py` (with `contactor_rain_g2_builder.py`, `_g3_`, `_g4_`), motion `scripts/contactor_rain_model.gd`. Built to the mockups `docs/plans/contactor-rain-g1..4-mockup.jpg`. **Approved by the owner and in the game since 28 December.**

![Mockup, front and rear](review.jpg)

| Grade | Height | Near | Middle | Far | Parts that hang | Places cut |
|---|---|---|---|---|---|---|
| G1 | 13.55 m | 80,888 | 26,854 | 9,626 | 0 | 86 |
| G2 | 15.09 m | 100,956 | 37,630 | 14,600 | 0 | 83 |
| G3 | 19.61 m | 110,712 | 42,660 | 18,008 | 0 | 82 |
| G4 | 22.44 m | 94,334 | 45,312 | 14,956 | 0 | 94 |

Limits: 130,000, 60,000 and 22,000 triangles. The places cut between different machines were read through, those within one machine only in part. What is left is meant: pipes entering vessels, ducts entering walls, beams in posts, rods that carry the trays.

## Openings
Places are metres from the south-west corner. Tiles are 2 m, counted from the north-west corner. Heights are in metres over the slab's foot.

| Opening | Edge | Place | Tile (column, row from the north) | Height | Grades |
|---|---|---|---|---|---|
| gas_in | west | y 5 | (0, 6) | 0.45 | all |
| gas_out | east | y 5 | (5, 6) | 0.45 | all |
| media_in | south | x 7 | (3, 8) | 0.65 | all |
| liquor_out | east | y 3 | (5, 7) | 0.65 | all |
| spent_out | north | x 1 | (0, 0) | 0.65 | all |
| heat_in | north | x 7 | (3, 0) | 1.05 | G2 to G4 |
| carbon_dioxide_out | north | x 5 | (2, 0) | 0.45 | G2 to G4 |

## The rain
- Behind clear panes stands a lit core of wet packing, with a tray of water at every storey. Between core and glass hang two sheets of falling water, painted strands on nothing. The panes are a breath of green with two soft streaks of sky.
- A sheet's pattern repeats after the length in its node's name (`ContactorRain0Fall155` is 1.55 m). The script lowers it by that much and starts again. Head and basin hide both ends.
- Speeds: 2.3 m/s for the front sheet, 1.8 m/s for the one behind.
- The splashing on the trays does not move. It fades in and out with the rain.
- Blower (G1 to G3), engine pulley (G1) and cooler fans (G2 two, G3 four, G4 six) turn. G1's radiator fans are fixed. G4's blower is closed in and has no moving part.
- Work starts and stops over 3 seconds. At rest the water is hidden: dry core, still trays.

## The towers
- **G1**: old timber, leaning in by 4 cm a metre. South and east carry windows in cream, green, blue and grey frames, with ochre and blue sheets between; north and west are boarded. Gallery with a gap where the ladder arrives, riveted tin duct, tank of odd plates.
- **G2**: white steel with bolted corner plates, dark window bars, three panes a storey, north side closed. **G3**: steel frame, two larger panes a storey, tall white head.
- **G4**: two stages. The cut corners go through basin, glass, frame, belt and both heads: 0.8 m on the lower frame, 0.58 on the upper. All eight sides are glazed. The ladder reaches the belt at a gap in its railing, a second one leads to the upper head.

## Checks
- **Pipes** (`--audit`): no open end at G2 to G4. Three at G1, all meant: the engine's exhaust and the outlets of two weighted valves, one of which slants.
- **Clashes** (`collisions.py`): see the table. Mended on the way: trays and packing that hung 3 cm off their frame, a switch box in the gas duct, G4's ladder cage against the silo house.
- **Loop** (G3, pictures just before and just after the restart): mean difference 0.53 of 255 at the front sheet and 0.44 at the back one, against 0.40 for any other step as short and 15 for two unrelated moments. The first run showed the two sheets changing places in the drawing order; the script now fixes that order. Only G3 was measured.
- **Script** (headless, all grades): hidden at rest, everything moves at work, hidden again after stopping.
- **Three distances** at work, with the game's own finishing step: [lod.jpg](lod.jpg).

## Where it leaves the brief, the draft or the mockups
- G2 has three glazed storeys and G3 four, as the drafts and the mockups show. The brief says four and five.
- The coal gasifier, stripping column, polishing columns and cooler are the first Contactor's drawings, moved and recoloured in memory. That file is unchanged, but a later change to it will reach these models or stop the build.
- G1's basin is old concrete, not brick. Its slab is the kit's plain one, without the mockup's cracks and brick edge.
- The vapour pipe on the stripping column arches higher than in the mockups.
- No people.

## Weak or unproven
- The game's sharper texture filter makes the rain whiter than in the mockups and in the plain pictures.
- Not tried in the running game: frame time, night, rain or snow, and see-through panes in front of a river or another tower.

## After the review
- **Flat steel of G3 and G4** (`steel_face`): long faces are cut across, each stretch of about 3 m carries one narrow bright band beside a dark one, slightly aslant. The base colour is lighter and neutral. The plates of the pressed tanks have more contrast.
- A frame now closes the slats round the gas duct (G2 to G4), a plate carries the side pipe on G4's belt, and G1's water deck is lined with dark timber instead of black.
- Checked again on all four: nothing hangs, no new open pipe end, three distances alike. Not repeated: the rain's loop and the script (neither was touched).
- Still open from the review: no cage on the stripping column's ladder at G4, the gallery's north-east part cannot be reached (G1 to G3), two silo posts end free (G3), the condenser house is dark from behind (G4).

## For the game (owner, 28 December)
- **Rain:** "fixed as textures or materials so they get less impacted by lighting". The colour now sits half in the picture that daylight lights and half in the water's own light. Measured on G2 in the running game: brightness 0.50 to 0.58 by day and 0.39 to 0.40 at 18:41 and 00:30, with the same hue.
- **Ducts:** "stainless and shiny". Polished sheet with bands at G2 to G4. G1's riveted tin duct stays.
- **Checked again:** pipes, clashes, `contactor_test` (615 checks), and the whole test run against the one before the installation: no new failure. **Not repeated after the ducts changed:** the pictures of the three distances.
