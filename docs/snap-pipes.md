# Pipes between snapped modules

`scripts/snap_pipes.gd` (owner, 2026-12-24). Two modules standing flush against each other join by themselves when one
has an outlet and the other an inlet for the same thing on their shared wall. Ports that meet on one tile join as
before. Otherwise a pipe forms along the wall between them, and the two work as if the ports met.

- **What travels this way:** heat, air, exhaust, steam, hot water, gases and liquids.
- **Gases and liquids** join only if both ports name what they carry (`carries`) and share a good.
- **Reach:** the pipe needs both ports on the shared wall. A port on any other side moves there instead, see below.
- **Height:** the pipe keeps as near the ground as it can. Ports up to 1.3 m high are joined straight; from higher ports the
  pipe drops to the lowest level clear of the joints it passes. Nothing runs above 6 m, and no pipe crosses a building.
- **While placing,** the pipes that will form pulse green.

Free, instant and not a building: nothing is saved, and the pipe goes when either module does.
Test: `tests/snap_pipes_test.gd`.

## Ports that move, and modules that pass goods on

`scripts/port_slide.gd` (owner, 2026-12-25). Every port keeps its set place for belts and pipes. When two modules touch and
one gives what the other takes, a port that is still free moves to the nearest point of the edge they share. A short flanged
pipe or roller bed shows where, and pulses green while placing.

- **What moves:** everything in the list above, palletised and loose goods, and liquid iron and steel.
- **Liquid metal** stays at ground level, 0.80 m up like a Molten Metal Channel. Inside each module a new clay-lined runner
  goes from the shared edge to the machine (`scripts/molten_runners.gd`), clear of everything that stands there, and loose
  stock in its way steps aside. The Process Chamber takes iron along its whole west side and pours steel on nearly every
  side; the Basic Furnace pours on its south side and part of its east side, so it may have to be turned; the Casting Mould
  takes steel on the northern half of its west side. Several furnaces can share one chamber. Iron and steel never cross in
  one yard. The ways are in `data/molten_ways.json`: run `tools/bake_molten_ways.gd` again when one of the three models
  changes.
- **Air goes to a Process Chamber first**, since it cannot work without; a furnace can.
- **Loose carbon** moves as well (owner, 25 December). Inside each module an open trough 1.2 m up, with a screw under the
  powder, goes from the shared edge to the machine (`scripts/carbon_runs.gd`). What a Lance blows with air goes in a closed
  pipe. The Lance slides out through its sleeve, so its own outlet stays and the chamber's inlet comes to it, along 24 m of
  the chamber's north side. The Carbon Source gives mostly on its west side; the Lance takes carbon on its east and part of its
  north side. A chamber takes a Lance before a Carbon Source. The ways are in the same file and come from the same tool.
- **Fumes** run on from module to module until they reach an Exhaust: through furnaces, Heat Sources, Ventilation and the
  Process Chamber, by the shortest way, with a short pipe at each shared edge (`flues` in `scripts/port_slide.gd`). A ruined
  module in between breaks the way. A Gas Pipe takes them to an Exhaust further off (docs/gas-pipes.md).
- **What stays:** a Lance's outlet, hot castings, shafts and cables, because machinery stands at those ports. Any
  port with a belt or a pipe on it stays as well.
- **One joint for one kind of goods** between two modules. An outlet can serve several neighbours, except air and exhaust,
  where one machine serves one module; an Exhaust takes the fumes of every module that touches it.
- **Passing on:** a module with a port for something also passes it to the next module it touches, so a Coal Store feeds the
  second Heat Source through the first. It works through any number of modules, and stops if one in between is ruined. Not for
  air; fumes have a rule of their own, above. Two stores never feed each other, since they share one stock.
- Coolant still comes only from a Coolant Tank or through another Cooling Station.

**Why ports may use every side** (owner asked, 25 December, whether one side a module would do). Counted in the 80 x 80 m steelworks:
of about 12 joints made by moving a port, only 3 or 4 would be left if each port had to stay on its own side. Lost would be
air to the chamber, steel to the Casting Mould, the second furnace's iron, heat to both furnaces, and coolant. Heavy
goods are limited already, by where their runners and troughs can go.

A works of 240 modules and 600 belts takes about 0.09 s to work out again after building something. Test: `tests/port_slide_test.gd`.
