# The Machine Tool, grades 1 to 5

*26 December 2026. First drafts, built and in the game. The looks wait for the owner. Costs and build times are provisional; each grade saws twice as fast as the one before (owner).*

![The five Machine Tools](plans/machine-tools.jpg)

Owner, 26 December: "Sawn lumber should be made in a cutter module rather than a dedicated lumber mill." Later the same day, on merging that Cutter with another module: "I suggest making it a machine tool at g1 and sliding all the other grades of machine tool to g2 onwards". There is no separate Cutter any more.

| | G1, saw bench | G2, lathe and drill | G3, milling machine | G4, precision grinder | G5, CNC cell |
|---|---|---|---|---|---|
| Was | Cutter G1 | Machine Tool G1 | Machine Tool G2 and Cutter G2 | Machine Tool G3 and Cutter G3 | Machine Tool G4 and Cutter G4 |
| Tech Level | 1 | 2 | 3 | 4 | 5 |
| Sawn Lumber an hour | 12 | 24 | 48 | 96 | 192 |
| Saws with | A round saw past which a carriage takes the log | The same | A band between two wheels | Eight blades in a frame | Saws and lasers in a cell |
| Cuts metal with | Nothing | A lathe and a drill on a line shaft, turned by a second engine | A milling machine, and a guillotine for sheet | A surface grinder, and a plasma torch for plate | A machining centre, and a laser for plate |

- Each grade does all that the one before it does. Grade 1 takes wood and nothing else, and is not lent any grade 2 goods: metal starts at grade 2.
- One machine runs one recipe at a time, so it makes lumber or metal parts, not both at once.
- All five stand on 16 x 10 m. The older machine tools stood on 10 x 6 m. Wood and metal come in at the west edge and goods leave opposite. Sawdust, offcuts and swarf leave at the east edge, 4 m further north, by trough or belt.
- The older machine tools had an inlet for coolant and one for a drive shaft that no recipe used. Both are gone: grade 2 has its own engine, and the grinder keeps its coolant in a tank.
- The derelict works to the south hold a Machine Tool G4 now, the same precision grinder as before. Its yard was widened by 6 m for it.
- A Workshop saws logs at half speed. The hall for Machining and Fabrication cuts metal as before and saws nothing.

## Materials, finish and engineering

- G1 and G2 are salvage: rusted corrugated roof, tractor engines, wood gas drums, bare timber. G3 is grey and blue painted steel. G4 and G5 are pale composite over dark steel, with orange only on moving parts. No brick from grade 3 up.
- Drives join up: belts and shafts run from each motor to its blade, chuck or drill, and every saw has a dust pipe to a cyclone or filter that drops on to the waste belt.
- A check of 24 moments of each machine's cycle found moving parts touching fixed ones only at rollers, slides, rails and bearings.

Code: `tools/blender/round_saw_builder.py` (G1 and G2), `tools/blender/cutter_builder.py` (G3 to G5), `scripts/machine_tool_model.gd` (motion), `scripts/process_lines.gd` (pace). Test: `tests/machine_tool_test.gd`.
