# Light wear on every painted building

Owner, 28 December 2026: "do a pass to apply these materials/ level of wear to the other buildings that use similar materials", after the Press had become cleaner.

`tools/blender/wear_kit.py` does this at the shared export step (`salvage_kit.export`). It takes everything a builder drew in the shared enamel and gives each flat plate one sample of a worn plate, and round or small parts the same paint as a running picture. Shapes, colours and moving parts stay as they were.

| Level | Tech Level | What one sees | Models |
|---|---|---|---|
| `used` | 1 to 3 | a few rust spots with short runs, rubbed edges on dark steel | Press G2, Assembly G1 and G2, Machine Tool G2 and G3, Rolling Mill G2, Mixer G2, Contactor G1 and G2, Compressor G2, Liquid Reactor G1 and G2, and the clean parts of the salvaged G1 models: Coker, Drawing & Extrusion, Electrolyser, Gas Reactor, Granulator, Settling Tank |
| `neat` | 4 | faint dirt, no rust to speak of | Press G3, Assembly G3, Machine Tool G4, Furnace G3, Rolling Mill G3, Coker G2, Compressor G3, Condenser G2, Contactor G3, Drawing & Extrusion G2, Electrolyser G2, Gas Reactor G2, Granulator G2, Liquid Reactor G3, Process Tower G2, Reformer G2, Settling Tank G2 |
| `clean` | 5 | almost new | Press G4, Assembly G4, Machine Tool G5, Furnace G4, Mixer G3, Coker G3, Compressor G4, Condenser G3, Contactor G4, Drawing & Extrusion G3, Electrolyser G3, Gas Reactor G3, Granulator G3, Liquid Reactor G4, Process Tower G3 and G4, Reformer G3 |

Left alone: the salvaged steelworks modules, tanks and stores, which have rust pictures of their own, and stainless steel, concrete, glass and brick everywhere.

![Before and now](before-and-now.jpg)

Checked: the painted area that looks each of six ways is the same as before on every model and at every distance (within 0.2 per cent); triangles went up 0.3 per cent near, 0.7 per cent at middle distance and not at all far away.
