# The Cutter, grades 1 to 4

*26 December 2026. First drafts, built and in the game. The looks wait for the owner. Costs and build times are provisional.*

![The four Cutters](plans/cutters.jpg)

Owner, 26 December: "Sawn lumber should be made in a cutter module rather than a dedicated lumber mill. That cutter at g1 should be lumber and a few basic goods only in its recipes and go up to g4."

| | G1, saw bench | G2, band mill | G3, gang saw | G4, laser cell |
|---|---|---|---|---|
| Tech Level | 1 | 3 | 4 | 5 |
| Sawn Lumber an hour | 12 | 24 | 36 | 48 |
| How it cuts | A carriage takes the log past a round saw, turned by an old tractor engine that burns wood gas | A band runs between two wheels and takes the top board | Eight blades in a frame open the whole log at once | A ring scans the log, saws and laser heads cut it in a cell |
| Second machine | A bench for frames | A guillotine for sheet | A plasma table for plate | A laser for plate |
| Also makes | Window Frames, Roof Tiles, Woodchips | + Roof Tiles G2, Window Frames G2, Magnetic Cores G1 | + Magnetic Cores G2 and G3, Window Frames G3 | + Magnetic Cores G4, Frames G4 |

- All four stand on 16 x 10 m. Logs come in at the west edge and lumber leaves opposite. Sawdust and offcuts leave at the east edge, 4 m further north, by trough or belt.
- G1 takes wood and nothing else, and is not lent any grade 2 goods.
- The mill in the Pulp and Packaging Works no longer saws logs. A Workshop does, at half speed.

## Materials, finish and engineering

- G1 is salvage: rusted corrugated roof, tractor engine, wood gas drums, bare timber. G2 is grey and blue painted steel. G3 and G4 are pale composite over dark steel, with orange only on moving parts. No brick from grade 2 up.
- Drives join up: belts and shafts run from each motor to its blade, and every saw has a dust pipe to a cyclone or filter that drops on to the waste belt.
- A check of 24 moments of each machine's cycle found moving parts touching fixed ones only at rollers, rails and bearings.
- Near by they have 19,000 to 25,000 triangles.

Code: `tools/blender/round_saw_builder.py` (G1), `tools/blender/cutter_builder.py` (G2 to G4), `scripts/cutter_model.gd` (motion), `scripts/process_lines.gd` (pace). Test: `tests/cutter_test.gd`.
