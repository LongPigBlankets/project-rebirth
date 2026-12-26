# The Mixer, grades 1 to 3

*Design of 26 December 2026. The recipes marked "in the game" work today; the three buildings are mockups, not models. Costs, power and speeds are proposals.*

| Grade 1 | Grade 2 | Grade 3 |
|---|---|---|
| ![The wheel pan](plans/mixer-g1.jpg) | ![The tipping pot](plans/mixer-g2.jpg) | ![The mixing tower](plans/mixer-g3.jpg) |

The [true-scale drafts](plans/mixer-drafts.jpg) behind them set the sizes.

Owner, 26 December 2026: concrete is made from cement in a mixer, blocks are made from concrete in a shaping module. Grade 1 is for Tech Level 1, grade 2 for 3, grade 3 for 5 to 6. "Mixer should be suitable not just for concrete but at G2 and G3 for acids, petrochem and anything else that needs mixing 2 or more substances."

## The three grades

| | Grade 1, the wheel pan | Grade 2, the tipping pot | Grade 3, the mixing tower |
|---|---|---|---|
| Tech Level | 1 | 3 | 5 |
| Mixes | Concrete and other wet, loose goods | Loose goods and liquids, acids included | The same, with fumes and strong acids |
| Machine | Two tractor wheels roll round a brick pan, two ploughs turn the mix back under them | One closed, rubber-lined pot with a stirrer in its lid | One sealed alloy drum under a weighing deck |
| Driven by | Two people walking the push pole | Motor, about 5 kW | Motor, about 15 kW |
| Loose goods come in | By barrow over the side | Skip hoist from two bays | Bucket lift to two silos |
| Liquids come in | Hose from a water tank | Two lined measuring tanks, water and one other | Two alloy tanks, piped up the back legs |
| Thick mixes leave | A gate at the front, then a trough | The pot tips forward over a hopper and belt | A flap under the drum, then a covered belt |
| Liquids leave | Never | A valve under the pot, then a pipe | A second valve, then a pump and pipe |
| Concrete an hour | 12 | 24 | 48 |
| Height | 4 m | 9.5 m | 17 m |

All three stand on 12 x 10 m. Loose goods come in at the west edge, liquids at the north, and everything leaves at the east. The ports slide to a shared edge like those of the other modules.

**One vessel for everything.** Each grade has one mixing vessel, not a concrete mixer beside a chemical one. Grades 2 and 3 are closed and lined, so the same vessel can take sand and cement in one order and acid in the next. The two ways out are what differ.

**Grade 1 never takes acid or fuel.** It is an open pan on brick. The rule that lets a machine make goods one grade above it at half speed has to leave liquids out here.

## Checked in the drafts

- Grade 1: the push pole passes 0.4 m above the tyres and the pushers walk outside the pan. A plank bridge carries them over the gate.
- Grade 2: the pot swings on two bearings. The drain comes apart under the valve before it tips; the lid hoses have slack. The skip chute reaches over the lid, so it has to hinge up before the pot tips.
- Grade 3: the drum stands on its own feet, so the deck carries only the silos and tanks. The fume pipe goes to a washer at the back right corner.
- Not checked: the swing of the pot and the skip in motion, and how the pipes meet a neighbour in the game.

## The chemical Mixer becomes grades 2 and 3

The game already has a Mixer G1 at Tech Level 3 and a Mixer G2 at Tech Level 5, for paint, cleaners, lubricants and the feed of the Granulator and polymer lines. Those are the owner's levels for grades 2 and 3. So: **keep one Mixer family.** The wheel pan becomes the new grade 1, the chemical ones move up one grade and get the new models. No save needs converting.

| | Goes to the Mixer | Why |
|---|---|---|
| In the game now | Concrete G1 to G3, paint, cleaning products G1 to G4, lubricant G2 and G3, feeds for the Granulator and polymer lines | Stirring only |
| Proposed for G2 | Soap (Toiletries G2 to G4), resins from formaldehyde (Thermoset Plastics G1 and G2), ammonium sulfate fertiliser liquor | Stirred together in one pot, at most warm |
| Proposed for G3 | Acid G3 from mineral salts, Acid G4 from flux | A salt stirred into acid gives off fumes: needs the sealed drum and the washer |
| Stays in the chemical plants | Acid G2, alkali, chlorine, formaldehyde, amine, olefins, thermoplastics | Needs gas, pressure, great heat, a catalyst or electric current |

The rule behind it: **if it only has to be stirred, it belongs in the Mixer.**

## Recipes in the game

Each takes an hour.

| Good | Batch |
|---|---|
| Concrete G1 | 4 cement + 8 sand + 2 water to 12 (owner) |
| Concrete G1, with spoil | 4 cement + 4 sand + 8 spoil + 2 water to 12 (provisional) |
| Concrete G2 | 4 Cement G2 + 8 Sand G2 + 2 water to 12 (provisional) |
| Concrete G3 | 4 Cement G3 + 8 Sand G2 + 2 water to 12 (provisional) |
| Concrete Blocks G1 | 8 concrete + 1 Low heat to 8 (owner), at the Press |
| Concrete Blocks G2 | 8 Concrete G2 + 4 rebar + 1 Low heat to 8 (provisional) |
| Concrete Blocks G3 | 8 Concrete G3 + 4 Rebar G2 + 1 Low heat to 8 (provisional) |

Until the new grade 1 is built, the Press or the chemical Mixer mixes concrete.

The Workshop makes concrete and blocks too, at half speed, so blocks are possible from Tech Level 1 (owner, 26 December: "Workshop should be able to do any recipe at 50 pc speed").

## Proposed cost

| | Materials |
|---|---|
| Grade 1 | 20 bricks, 15 wood, 4 iron, 2 tyres |
| Grade 2 | 15 steel, 10 concrete blocks, 2 frames, 2 vessels, 4 pipes, 4 rubber, 1 motor |
| Grade 3 | 30 steel, 10 Durable Alloy, 20 concrete blocks, 4 Vessels G2, 8 Pipes G2, 2 motors, 1 integrated electronics |

Grade 1 asks for no concrete, so the first mixer never waits for the thing it makes.

## What to put right when building from the mockups

- Grade 2: the liquid pipe and the belt stop short of the slab edge; both must reach it. The skip has a spout under it as well as the chute; it needs only the chute.
- Grade 3: the picture runs the liquid pump into the covered belt, and the belt into the cabin. They are two separate ways out, as in the draft: the belt from the flap under the drum, the pipe from its own valve.
- Grade 1 is right as drawn.

## Next

The owner's yes to the three looks, then the models. The drafts are drawn by `mixer_g1_part.py` to `mixer_g3_part.py`, and the briefs are `brief_mixer_g1.md` to `brief_mixer_g3.md`, all in the notes folder `mockups-dec26`.
