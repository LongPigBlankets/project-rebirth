# Visual technology levels (draft proposal, piloting)

Goal: a player can read how advanced a module is from the strategy camera, without the inspector.

**Grade (G1, G2, …) and visual technology level (TL1–TL5) are separate scales.**
- Grade is the upgrade step within a module's own ladder.
- Technology level follows the real equipment's era and technology, so it applies across all modules. A G1 of an advanced building can be TL4 or TL5; a G3 of an old craft can still be TL2.
- Each rung's technology level is set in its spec (`tech_level`), and its materials and accents follow that level.

| TL | Era | Base materials | Accents | Real-world basis |
|---|---|---|---|---|
| TL1 | Craft, before about 1800 | Timber, rope and leather, stone or brick footings; iron only as straps and nails | None. Undyed natural materials, hand levers | Craft works, water mills |
| TL2 | Early industrial, about 1800–1880 | Brick + dark cast or wrought iron, riveted plate | **Brass and copper fittings**: gauges, oilers, valve bodies, nameplates. Leather belts. Black enamel with a **thin red or gold lining stripe** on machine frames | Victorian machinery, lining-out |
| TL3 | Electrified industrial, about 1880–1940 | Dark painted steel, early welding | **First electrification**: black cables on cleats, grey cast junction boxes, porcelain insulators. **Yellow crane hooks** | Early electric drives; fire-service red |
| TL4 | Post-war industrial, about 1940–1990 | **Painted steel in the industry colour** (see below) | **Safety-colour era**: **safety-yellow** handrails, guards, kick plates and stair nosings (RAL 1003). **Yellow/black hazard stripes** on moving-part guards. **Yellow electrical boxes** and push-button stations. **Black cables with a yellow tracer line** in galvanised trays. **Red pressure vessels and receivers.** **Pipe colour bands** (water green, steam silver, air light blue, gas ochre, acid orange). **Stack lights** | ISO 3864 safety colours; BS 1710 / ISO 14726 pipe identification |
| TL5 | Modern automated, about 1990 on | Shiny grey or stainless; light-grey cabinets (RAL 7035) | **Clean automation**: glass guard panels, **LED status strips** (teal or cool white emissive), **orange robot arms or manipulators**, emissive HMI screens. Cables hidden in trays; few loose pipes | Modern automated lines |

## Industry colour (owner, 2026-09-17)
> **Superseded.** The colours are in `data/catalog/style_tokens.json`. Since 23 December 2026 the four new plants are the finish standard (its `finish_standard` section): chemistry takes their oxide red, teal, blue and dark green instead of purple or forest green, and pale bodies are right at TL4.

The painted accent colour identifies the building's industry. Model it with the kit's `blue` material; the game factory tints it by the spec's `category`:
- manufacturing: burgundy
- metallurgy: muted blue
- chemistry and petrochemistry: purple
- power: mustard yellow

Silver and stainless parts, black iron, brick and timber are never recoloured. Safety yellow (TL4 accents) is brighter and more saturated than the mustard power paint, so the two stay distinct. Blender renders still show `blue`; judge the colour in the game preview.

## Rules for builders
- **Red is rare and deep:** real red pressure vessels and receivers at TL4 only, and oxide red coats on fired heaters and furnaces, as on the Petrochemical Plant (owner, 2026-12-23). In chemistry red means hot, so a gas receiver there is blue, as on `compressor_g3` (owner, 2026-12-23). **No fire points** (owner, 2026-09-18): fire suppression will be its own amenity module, so modules carry no fire signs, extinguishers or bucket racks. Never large red boards, bucket racks or unexplained red tanks.
- **Module ladders start with brick** (owner): a module's lowest rung is TL2 at the earliest, brick and dark iron. TL1 timber belongs to primitive buildings such as tents and rudimentary workshops, not modules.
- **Follow the rung's `tech_level`, not its grade.** If the spec has none, propose one from the design's era.
- **Accent materials** come from the kit: `safety_yellow`, `signal_red`, `cable_black`, `brass`, `cabinet_grey`, `beacon_green`, `beacon_amber`, `beacon_red`, `led_teal`. Each costs one surface, so use at most 2–3 per asset, on parts facing the sw/ne game cameras.
- **Accent area:** about 3–8 % of the visible surface. It must read at strategy distance without repainting the module.
- **Signature placement:** the level cue appears near the **power input port** (junction box, starter or control station) and on **one tall element** (stack light, tank, crane hook, rail).
- **Accents must be functional:** a cable runs from the power port to a motor, and a red vessel is a real receiver or fire-water tank. Leave out any accent the machine would not have. A TL3 water turbine has no electrics, so it simply has no cables.
- **Helpers:** `striped_cable(b, name, points, r)`, `hazard_band(b, name, centre, axis, r, width)`, `stack_light(b, name, base, lamps)`.

## Proposed levels for existing work
| Module rung | TL |
|---|---|
| Water Wheel | TL2 |
| Hydro Turbine (Leffel Francis, 1885–1910) | TL3 (no electrics) |
| High Power Hydro Turbine (Pelton in a dam) | TL4 |
| Retort G1 (copper on a brick cradle), G2 (brick bench), G3 (electric inert vessel) | TL2, TL2, TL5 |
| Steam Engine, Steam Turbine, Supercritical Turbine | TL2, TL3, TL5 |
| sCO₂ Turbine (radial skid) | TL5 |
| Rolling Mill G1 (three-high, 1860–85), G2 (two-high reversing, 1905–30), G3 (four-high Steckel) | TL2, TL3, TL5 |
| Drawing & Extrusion G1 (1890s), G2 (1935–55), G3 (modern line) | TL2, TL4, TL5 |
| Compressor G1 (brick blowing-engine house), G2 (electric piston, 1900–40), G3 (multistage centrifugal), G4 (hyper/hermetic) | TL2, TL3, TL4, TL5 |
| Burner G1 (firebox/grate), G2 (forced draught), G3 (recuperative), G4 (oxy-fuel) | TL2, TL3, TL4, TL5 |
| Machine Works, Assembly | TL2, TL3 |
