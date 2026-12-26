# Gas Pipes

`scripts/gas_pipes.gd` (owner, 25 December 2026: "Fumes should be a gas and gas can travel via pipes"). A pipe the player lays
between modules that do not touch. It carries fuel gas, or the fumes of a furnace, a Heat Source or Ventilation.

- **Laying:** like a conveyor (`scripts/conveyor_route.gd`). Click where it starts, then where it should go; it bends by itself.
  A tee is placed by hand and joins several outlets, or shares one between several inlets. It runs either way.
- **What it joins:** the set gas and fume ports of any module. Two ports that name their gases must share one; a port that names
  none takes what stands at its own height. Fuel gas never goes to an Exhaust, nor fumes to a burner.
- **An Exhaust** takes a pipe at any free stretch of its wall, not only at its port. Not where the soot is raked out: the Large
  Exhaust's door on the south, and the north side of the small one.
- **One gas to a pipe.** Where two meet, neither flows and the pipe says so.
- **Handing on:** a module that touches a machine with a pipe hands it its fumes, so one pipe can serve a whole block
  (`flues` in `scripts/port_slide.gd`).
- **Limits:** 6 of gas an hour at grade 1 (owner, 25 December 2026), a fifth of what other G1 lines carry. `RATE` has 12, 24 and
  48 for the higher grades, a provisional doubling. Fumes are not held to it: they are counted in the Exhaust's own units, 100 or
  500 an hour.
- **Production lines:** a line of machines (`scripts/process_lines.gd`), such as Gas Reactor to Contactor for Phosgene, runs through a
  Gas Pipe as if they touched. A line sends what its batch uses or makes of gas, whichever is more. When lines share a pipe and it is
  full, the one with the higher priority goes first and the other slows down and says so. Two gases never share a pipe.
  Machines that touch have the same limit, by the grade of the lesser one.
- **Height:** the middle is 0.45 m up, as high as the gas ports. Only where it ends at a higher port, such as a fume outlet at
  3.2 m, does it climb.
- **Not carried:** air, heat and steam. They still pass only between modules that touch.
- **Cost** (provisional): 1 Piping and 1 hour a tile. G1 only.

## Which pipe carries what (the owner's options, 25 December 2026, not decided)

1. Gas in ordinary pipes at the same rate as liquid.
2. A Gas Pipe of its own at 6 an hour, and gas in a liquid pipe only from a Compressor. The first half is what is built.
3. One pipe for gas and liquid. Gas goes at 30 an hour, and at 60 when a Compressor on the line pushes it.

Recommended: 3. One tool to lay, no liquefied goods, and a Compressor that is an upgrade instead of a gate. Fumes would keep the
Exhaust's own units, because a furnace's 75 an hour would need three pipes. The plan below belongs to option 2.

## Gas to liquid (proposed, not built)

Owner, 25 December 2026: gas should "be turned to a liquid only after a compressor into a liquid pipe". Today nothing turns gas into
liquid, and gas and liquid ports never join, so nothing breaks the rule. The four Compressors are models without a function.

- The Compressor gets gas inlets and one liquid outlet and moves up to 30 an hour at G1, so five full Gas Pipes fill one liquid pipe.
  G1 runs on a shaft, G2 to G4 on electricity.
- The good stays the same and only its state changes. It may then go by liquid pipe, stand in Liquid Storage and ride a lorry in a
  vessel. A machine that uses it turns it back into gas by itself.
- By grade, roughly as pressure and cold allow: G1 Fuel Gas (a game simplification), Ammonia, Chlorine, Phosgene. G2 Carbon Dioxide,
  Ethane, Olefins. G3 with coolant: Oxygen, Nitrogen, Methane, Hydrogen and the rest. Never Acetylene, which explodes under pressure.
- Needed first: a general liquid pipe, since only the Water Pipe exists, and machines that draw their gas from a pipe. Most orders still
  take it straight from the settlement's stock.

Models: `blender -b --factory-startup --python-exit-code 1 --python tools/blender/gas_pipe_builder.py -- --output assets/conveyors/gas`,
then import. Test: `tests/gas_pipes_test.gd`.
