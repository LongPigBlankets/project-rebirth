# Batch 2: owner rulings and the answers that settle review findings

Rulings of 2026-09-19, after the nine adversarial reviews. A revision pass applies these; where a ruling cancels a
review finding, that is said here so nobody re-fixes it.

## 1. Heat ports are not a player connection

**Ruling.** A heat port is a feature of the data object only. The player never runs a connector to it the way they run
a pipe: heat moves either between two modules that touch, which the simulation resolves from the ports themselves, or
through the **Process Heat Recovery module's own interface**, the one that opens the red and green tile map mode for
drawing a buried run.

**Consequences.**
- There is no heat pipe piece in the linear kit, and no heat port ever appears in a pipe network.
- A brief must not describe a heat connection the player makes by hand, or a heat header the player routes.
- The orange heat colour still applies to the port band, the Recovery module's header and branches, and the buried
  run in the map mode. Never red.

## 2. Modules rotate, so a port face is not fixed

**Fact, verified in the game code** (`scripts/main.gd:326` cycles `build_rotation` with **R**;
`scripts/industrial_modules.gd:65-79` rotates each port's tile *and* its direction vector by the building's
`quarter_turns`). A Burner's east heat outlet can be made to face north, south, east or west by rotating it.

**This cancels a family of review findings**, which assumed a port face was fixed:
- `process_column`: "heat can only arrive from the west or north", and the Contactor's contract being unworkable.
- `forming_a`: the west-edge clash between `heat_in` and `stock_in` is still real where **one** neighbour must cover
  two tiles, but not because a Burner can only face one way. Re-judge it as a tile-occupancy question.
- Any finding of the form "nothing can dock with this because the only source faces the wrong way" is void.

**What stays real** is tile occupancy: a 3×3 neighbour docked on one port covers three tiles of that edge, so two
ports on the same edge within three tiles of each other cannot both be served by 3×3 neighbours. Briefs must be
judged on that, not on compass direction.

## 3. Two earth materials, added to the token library

Neither existed, so twelve briefs and about thirty components were using the iron-brown token for soil and would have
read as rusted metal.

| Token | For | Look |
|---|---|---|
| `Shared_SoilFurrow` (`soil_furrow`) | farm fields | Ploughed earth. **The kit lays it as furrowed rows, each row flipped against its neighbour** so the ridges do not repeat and the field reads organic rather than stamped |
| `Shared_SoilCompact` (`soil_compact`) | ramparts, ditches, proof butts, range backstops, clamps | Compacted earth: denser and a little lighter than the furrow, still earth brown |

Both are `base.soil`, allowed at every technology level, never painted. Adding a coverage class filled the ID grid
the coverage pass uses, so the grid was widened from 26 colours to 63 (`review_render.py`).

**Still to build:** a kit helper that lays a furrowed field with the alternating flip, so every farm gets the same
treatment rather than each builder inventing rows.

## 4. The Farm ladder has ports

**Ruling.** Farms are not port-free. Every farm rung carries:

| Port | Class | Height | Carries |
|---|---|---|---|
| `water_in` | `liquid` | 0.65 m | irrigation and stock water, by pipe |
| `waste_out` | `liquid` | 0.65 m | slurry and wash water, by pipe |
| `fertiliser_in` | `palletized` | 0.8 m | bagged fertiliser, by conveyor |
| `produce_out` | `bulk` | 0.8 m | the chute output |

This replaces the writers' `crop_out`-on-G3-only arrangement and cancels the open question about whether the ladder
should be port-free. The review's finding about **chute fall** stands and must be fixed: a grain chute needs 40° or
more, and the briefs drew 6–7°. The review's point that cane and hops do not go down a chute also stands — those
leave by cart, and only what suits a chute should be listed in `produce_out.carries`.

## 5. The electricity port stays as it is for now

Installed rungs keep their `electricity_out`. Do not edit them, and do not raise it again in this batch. New briefs
still add no visible electricity connection.

## 6. Findings that still stand

Everything the reviews raised other than the two families cancelled in section 2, in particular: the dimensional
failures (seven of eight farm and training briefs, nine civic briefs, the cleanroom on its own pad), material lifted
with no lifting device, the casting mould pouring uphill, shaft speeds out by an order of magnitude, hydrogen and
chlorine sharing a vent stack, the gasholder seals, and the padding habit of spending a component on paint or lagging
that belongs in the surface it sits on.

## 7. Gas Storage G3 is the compressed-gas spheres

**Ruling.** Keep the spheres as the industrial rung. G1 and G2 are water-sealed bells at near-atmospheric pressure
and buffer hours; G3 holds gas compressed and is the rung that lets a settlement stockpile it. The review's finding
about red area still stands: cap `signal_red` to a girth band at each sphere's equator plus the relief bonnets,
not whole hemispheres.

## 8. The Reactor splits into two ladders

**Ruling.** Gas-phase and liquid-phase reactors become separate ladders, because they are separate machines: a
fixed-bed or fluidised gas reactor (contact process, synthesis, cracking) against a trickle-bed liquid reactor
(hydroprocessing). This cancels the "two feed pairs on every rung" finding and the idle ports that caused it: each
ladder carries only the pair it uses.

The four written `reactor_g1`-`g4` briefs are re-cut along that line in the revision pass. Grades restart at G1 in
each ladder; the design document's ladder table needs the same split.

## 9. A slotted module is the same grade, and its recipe is chosen on the column

**Ruling.** Slotting a module into a Process Column does not change its grade. The recipe a slotted section runs is
chosen through the **Process Column module's own interface**, not on the section.

This settles the eight Contactor and Reactor briefs and cancels the open question they all carry. What a slot form
loses physically (its circulating pump, its own sump, its edge ports) is a description problem, not a grade problem:
the chassis supplies those services, and `slot_form` says so.

## 10. Nuclear reactor: later, and large

**Recorded for a future batch.** A nuclear reactor is a single large module, **8x8 or 10x10 tiles**, not a rung of
any existing ladder. The design document already places it beside the Boiler rather than above it. Nothing in this
batch designs it; the note exists so nobody folds it into the Boiler or the new gas Reactor ladder.

## 11. Connector areas replace repeated same-class ports

**Ruling.** Where a module needs several connections of the same kind, they gather into one **connector area** on a
single edge tile, instead of one port per good. This was forced: `column_g3` needed nine ports on eight edge tiles and
could not be built, `column_g2` needed every tile it had, and **74 of 122 ported modules** carried two or more ports
of one class.

| Area | Grid | Holds | Carries |
|---|---|---|---|
| `pipe` | 3 across x 2 high | 6 | liquid, gas, hot water, steam, air — **liquids and gases share one area** |
| `conveyor` | 2 x 2 | 4 | palletized solids |
| `chute` | 2 x 2 | 4 | bulk and carbon |

- **An area banks connections of one class on one side.** Two inputs of a class bank together; an input and an
  output of the same class stay two single ports on opposite edges, because that is what an area would force anyway.
- **Inputs and outputs never share an edge.** Opposite edges are the default. Adjacent edges are allowed only where
  the engineering or the layout earns it, and the brief must say why in `adjacent_areas_reason`.
- **The stubs are spaced, not stacked in one spot**: the pipe area is three columns 0.6 m apart at two heights
  (0.65 m and 1.25 m), the conveyor and chute areas two lanes 0.9 m apart at two levels. Each stub carries its own
  class-coloured band, so the player reads what is connected from the bands rather than from the tile.
- **Adjacency classes keep a single port and their height tier**: `heat`, `mechanical`, `molten_steel`,
  `hot_cast_steel`, `exhaust`. These connect by touching or are always one per module, so an area would be wrong.
- **Each connection in an area is routed on its own.** An area is a bank of stubs that the linear kit's pipes, belts
  and chutes plug into, and every stub takes its own run to wherever that good comes from or goes. An area is *not*
  an adjacency dock: one neighbour does not take all of it, and two connections in one area may serve two different
  buildings. The classes that dock by touching are the ones in `adjacency_classes`, which is exactly why they keep
  single ports.
- The player assigns which run carries which good the same way they draw a Process Heat Recovery run and choose a
  slotted section's recipe: on the module, not by picking a tile.
- **Open for the owner: whether some gases may not share an area.** The electrolyser banks hydrogen and chlorine as
  two outputs of one class, which puts their stubs about 1.2 m apart on one face. Real plant separates them, and they
  make an explosive mixture. Either `pipe` areas gain a rule that named pairs never bank together, or hydrogen
  becomes its own class. Until ruled, briefs may bank them and must say so in `open_questions`.

Column G3 goes from nine ports on eight tiles to four: a liquid-in area, a liquid-out area, the vapour gas port and
the heat port.

## 12. Cleanroom: flat roof with four long skylights, on a 6x6 pad

**Rulings**, which settle the three questions that were blocking the whole Cleanroom ladder.

- **The enclosure has a flat roof, and it is allowed one.** It carries **four long skylights** running the length of
  the deck. That answers "is a flat sealed deck with a parapet a roof under section 5" with a plain yes: the
  Cleanroom joins the Workshop, housing and storage as a thing that may be roofed, and it should read as a roof
  rather than as a lid pretending not to be one. The skylights are also what stops a large flat panel enclosure
  reading as a blank box from the strategy camera.
- **The footprint is 6x6 tiles**, not 5x5. That was the alternative to cutting the attachment bays to three, and the
  owner chose the space: a 6x6 pad carries **four bays** so the seven lithography and medical attachments have
  somewhere to go without the entry suite overlapping them.
- All four rungs keep the same footprint, so the ladder stays a drop-in.

## 13. Gases may share a connector area

**Ruling.** The question raised in section 11 is closed: gases may bank together, including hydrogen beside chlorine.
A `pipe` area carries liquids and gases as written, no pair is forbidden, and no class is split out. Briefs that
flagged this in `open_questions` should drop the question.

## 14. Process Heat Recovery G1: weathered iron, and only the runs the player connected

**Rulings of 2026-09-23**, from the review of the first Blender builds.

- **At TL1-2 / G1 the inlet pipework is weathered iron, not heat orange.** This narrows section 1 for this rung: the
  orange stays on the heat port bands and in the map mode's buried runs. Later rungs are decided with their briefs.
- **The inlet is configurable.** Not every pipe is in use until the player connects a run through the module's
  interface, so the model carries every piece as a switch part (`docs/asset-workflow/shared-contracts.md`) and shows
  the tines, manifold runs and hub for exactly the connected slots, in any of the 64 combinations of six.
- **The manifold is a rake's bar**: tines rise from collars at the very edge and curve in to a manifold only a bit
  larger than they are, lower and nearer the plenum, which ends in the outermost connected tines and never in a dead
  end.

