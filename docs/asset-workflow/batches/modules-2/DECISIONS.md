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
