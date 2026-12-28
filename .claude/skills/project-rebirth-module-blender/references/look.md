# What the owner has ruled about modules

Rulings up to 27 December 2026. A newer word from the owner wins over anything here. The four large plants (refinery, petrochemical, chemical, polymerisation) are the standard of finish.

## Shape

- All grades of a module stand on the same footprint.
- **A grade is an improvement, not another machine.** It keeps everything the grade below has, in the same place, adds equipment that opens more recipes, and makes twice as much.
- Each higher grade fills more of it, with large, heavy machinery that is visibly joined together. Loose props around a small machine read as empty space.
- A module shows **one** mechanism that says what it does: a press pressing, a rotor going into a motor. It stays in the same place in every grade. A viewer should name the module without its label.
- Grade 1 is open. Higher grades are more encased, in steps: a guard or booth, then a body behind the main machine, then most of it. Machine Tools stay less enclosed than Assembly.
- Avoid plain boxes. From Tech Level 4 a body has diagonals, cut edges, a changing section, and electronics, coolers and hoses standing out of it.
- Aim the highest grade at a driverless works of about 2030, with some machinery on view. Smooth science-fiction hulls were turned down.
- Beams share the section of their pillars and are joined by bolted flanges and braces.
- Stores, tanks and other passive modules stay plain.
- Round vessels get round walkways. Slim round pillars stand against the edge of the walkways and link them; no square frame that sticks out round a drum. Tall upright vessels under pressure may stand in a square derrick.
- Bodies of Tech Level 5 have bevelled corners **and** bevelled roof edges. Check the export: bevels have come out sharp before.
- Every roof or deck that can be walked on has a ladder or stair that can be seen. The owner makes exceptions: the Press G3 and G4 have none ("remove the stairs on G3 and G4", 28 December).
- No huts, no open water boxes, no loose sheds on a plant.
- What stands on a roof (fans, towers, their flanges) fits on its flat part and never hangs over an edge.

## Materials by Tech Level

| | |
|---|---|
| 1 and 2 | Machinery of the 1960s to 1990s, salvaged and mended with wood, brick and corrugated sheet. Not Victorian. Rust in soft streaks, never rectangles or one picture repeated. |
| 3 | Painted or grey steel. No brick from here up. |
| 4 | Composites and alloys, pale over dark steel. |
| 5 | More advanced again. |

- Yellow is for safety only. Orange marks moving and gripping parts at the top grades.
- **Chemistry and petrochemistry: stainless steel, cream, off-white, white and dark metal. No terracotta, no red-brown paint.** Purple is the mark of petrochemicals: one or two bands or stripes. Teal, yellow and other colours only by exception, on one or two small things. (This replaces the older rule of a colour for each function.)
- Early plants (Tech Levels 1 and 2) are patched together from recovered metal in **many** faded colours, as on Assembly G1, Machine Tool G1 and Liquid Reactor G1, with wood and old brick. Nothing on them is spotless: chipped paint, rust runs, soot.
- Stainless steel is a little dark, so that its reflections stand out.
- An extension takes the colour, material and finish of the machine it extends.
- Bright steel needs something to reflect: `STAINLESS` with painted bands (`SHEEN` in `assembly_kit.py`), on a middle grey.
- From Tech Level 3 use `advanced_enamel` and `advanced_turned`. The older shared coat looks like bark from a distance.
- A window is a clear pane with something behind it. A roof window is a real hole with a frame, never a dark slab. Roofs are folded sheets with laps and gutters.

## Goods, pipes and heat

- One conveyor runs along the back edge, 0.8 m high: in at one end, out at the other. Nothing stands behind it.
- A machine that works on goods away from the conveyor has its own conveyor to it, or an enclosure that hides how the goods get there.
- The conveyor may stop where goods pass through the machine and start again where they leave. Something then fills the strip it left.
- Loose goods go by open trough, gases and liquids by pipe. Pipes stay low, take short ways and do not climb over anything taller than 6 m.
- **Pipes run straight along the plot and meet a vessel square on:** through its middle line, into the middle of a flat face, or upright into a lid. No pipe meets a wall at a slant.
- Every pipe that carries something in or out ends in a real flange exactly on the edge of the plot. A pipe that enters masonry has a visible joint there: a plate, a collar, bolts.
- A pipe has a pair of flanges wherever it is joined, supports along the way, and no bend that a real pipe could not make.
- Heat passes by touch, through a covered brick channel, or by pipe along with steam.
- Dust and shavings leave by a waste port. Draw how they get there.

## Physical sense

- Everything is held up by something, and every drive leads from a motor to what it turns.
- Moving parts have room to move. Two wheels on one belt turn at speeds that fit their sizes.
- Hydraulic cylinders lengthen and shorten with what they push; hoses reach both ends.

## A machine looks like what it is

- The equipment people know from the real machine is there and can be seen: a hydrogen electrolyser has a long round cell with ridges, not a closed box behind something else (owner, 28 December 2026).
- The first grade fits its recipes: simple work, such as boiling brine or sorting scrap, gets an early, improvised machine and does not wait for a modern plant.

## Working with the owner

- Plain words, pictures first, one recommendation.
- Draft, then mockup if asked for, then build. One module at a time unless told otherwise.
- The owner sets batch quantities.
- For each rebuilt module put a before/after pair in the Desktop folder "Project Rebirth Marketing Assets".
- "Show me in the game" means the way Assembly was shown: every grade in the running game, two by two, with its name.

## Wear and plates (owner, 28 December 2026)
- Wear fades as the Tech Level rises: a trace of rust up to 3, faint dirt at 4, nearly new from 5. Only salvaged first grades are really rusty.
- Few, large plates. From Tech Level 4 one shell covers a whole face, with one small pale screw in each corner and dark bands between shells (Machine Tool G4, Press G3). No rows of rivets there.
- `tools/blender/wear_kit.py` does the wear at the export: add the model's file name to `LEVELS`, and draw liquids and goods in `advanced_kit.GOODS` so that they stay free of rust.
- Kit materials show both sides, so a plate turned inside out looks right in every picture. Compare the area per direction with the last version by numbers when a step changes many models.
