# Gas Power Plant G2 · TL5

Installed G2 model based on the approved second study. Retain the existing 10,000 kW rating, 200 fuel per game-hour at full load and four attachment stations. The asset depicts an upgraded gas turbine core. Heat recovery, fuel conditioning, steam generation and exhaust treatment remain separate attachments.

## [Blender review](index.html#power)

[Editable model](../../../../../../art_source/industrial_cores/large/power_g2/power_g2.blend) · [Measurements](../../../../../../art_source/industrial_cores/large/power_g2/checks.json)

The two blue machines retain the stepped silhouette of the second study. Both have silver burner crowns, split flanges, external fuel lines and flared turbine sections. The west train routes its exhaust between the machines to the rear chimney. The narrower stack bases keep the G1 attachment geometry. The front metering skid and auxiliary cooling equipment occupy the spare service areas. Four occupied floors sit below the rooftop air handlers.

The saved scene passed checks against the G1 utility positions, 24 attachment faces and 12 exhaust paths. The rear turbine discharge fits the removable stack inlet and the existing generator collector. The G2 model now has a dedicated [game asset](../../../../../../assets/buildings/gas_power_plant/gas_power_plant_g2.glb). The exhaust-treatment swap omits the G1 transitions and hides the removable G2 inlet with its chimney. The north discharge meets the replacement collector. Godot generates the mesh LODs on import.

The first game capture showed white transformers. Baking the burgundy paint, original wear and base texture colours into one vertex layer restored them. The installation checks include [the running core](../../../../../../art_source/industrial_cores/large/power_g2/godot.png), [the switchyard](../../../../../../art_source/industrial_cores/large/power_g2/godot-grid.png) and [four attachments](../../../../../../art_source/industrial_cores/large/power_g2/full.png).

From the repository root, rebuild and check both models with

```sh
blender -b --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- power_g2
blender -b --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py -- power_g2 power
```

## Switchyard revision

[Compare both grades](power-comparison-grid.png) · [H pylon](../../../../../../art_source/industrial_cores/large/power_g2/takeoff.png) · [Transformer banks](../../../../../../art_source/industrial_cores/large/power_g2/banks.png) · [Original transformer](power-transformer-reference.png)

G2 uses three full-scale instances of the installed 400–800 kV transformer, each with its own fan banks. The build reads the six terminal markers from the asset. The short bushings connect to the underground feeds. The tall bushings feed three separate overhead busbars. Each phase has a six-conductor jumper with hexagonal spacers, paired glass insulator strings and corona rings.

The 48 m tower has a 32 m crossarm and two shield-wire peaks. The centre jumper connects to the existing cable socket at 20.5 m. These are visual changes only. The plant retains its game power rating and single output port. The geometry checks cover mesh alignment and fit within the plot. The compressed yard is a game representation, with no real-world electrical clearance calculations.

To refresh the game asset after rebuilding the model, run

```sh
blender -b art_source/industrial_cores/large/power_g2/power_g2.blend --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --import
godot --headless --path . --script tests/gas_power_plant_test.gd
godot --headless --path . --script tests/power_extensions_test.gd
AGENT_GODOT_WINDOW=1 godot --path . --resolution 1728x1080 --script tests/power_extensions_capture.gd -- g2
```

## Working layout

Keep the 40 × 120 m slab (4,800 m², 20 × 60 tiles), ground-centred pivot, front at −Y and switchyard at +Y. Target 66 m chimneys within the 72 m chimney allowance. Other equipment stays under 60 m. Allow four workers, access from the front, 1.2 m control height and clear walkways around the machinery. Each turbine discharges to its own stack. Keep the rear stack removable for the scrubber's generator option. Keep two rotating shaft couplings, stationary at idle, and separate lower tank shells for fuel tinting.

Preserve the 4 × 6 m attachment stations at X ±20, Y ±30 with five connections per station at Z 1.52 m. Retain the six G1 utility terminals in [plant_power.py](../../../../../../tools/blender/industrial_cores/large/plant_power.py). Gas and water enter at the front. Electricity, exhaust and hot water leave at the rear, where coolant enters. Match the pylon centre connection at (−3, 60, 20.5). Keep the attachment duct routes and switchyard clear. Verify actual geometry and game LOD costs against G1 before installation.

## Reference views in order

- [front.png](../../../../../../art_source/industrial_cores/large/power/front.png)
- [grid.png](../../../../../../art_source/industrial_cores/large/power/grid.png)
- [rotors.png](../../../../../../art_source/industrial_cores/large/power/rotors.png)

## Review of the first study

The [G2 concept](power.png) shows two long turbine trains, one per stack. The original brief called for four. The larger pair makes the high-pressure and low-pressure casings easier to distinguish from G1. Proposed for approval as two trains, with the existing aggregate power rating. Keep G1 unchanged. The visible interface boxes in the concept need correcting to two per side in the model. Retain the existing rear stack replacement and four attachment duct routes. The control building needs accessible entry clearance beside the two tanks. Confirm the three transformer leads connect to the H pylon in the reverse view.

## Concept prompt

One polished Blender-style industrial game asset concept. Replace the older Gas Power Plant in reference 1 with a distinctly upgraded TL5 Gas Power Plant G2. Keep EXACTLY the reference's 40 m by 120 m long, narrow 3:1 plot, front to rear layout, and utility interfaces. One large unified asset, no side attachments on display. Three-quarter isometric orthographic landscape hero shot, front at lower left, rear at upper right. Camera 30 degrees above the horizon shows the whole long right flank and the short front. Show the entire concrete slab, all four corners and tips of both stacks and the H pylon with margin. Neutral warm light-grey studio ground and backdrop. Detailed, legible, clean industrial scale model for Project Rebirth. Soft bright daylight, restrained weathering, realistic ground contact and ambient occlusion.
Dominant front half: FOUR giant fully exposed roofless turbine-generator trains, two across and two deep like the reference. Enlarge the machines substantially vs reference 1. Each is a strong long horizontal shaft parallel to the long side, wide ivory rectangular air intake with dark fine louvers, a bolted dark petrol-blue high pressure section, silver ring of individual combustion cans around its waist, flaring larger low-pressure turbine with steel reinforcing ribs, bright steel coupling to a chunky ivory generator with teal end caps. Use reference 3 as the turbine detail guide. Heavy concrete pedestals, amber safety railing, grated elevated access gangways, neatly bundled yellow fuel feeds, insulated pipe bends, instrument cabinets and real maintenance clearances. Emphasize turbine machinery. NO roof, gantry or enclosure hiding the turbines.
Two very tall slender exhaust stacks along the near long side, one per pair of turbines, 66 m, pale warm white with broad red warning bands, ring galleries and dark open lips. Each grows from a new compact silenced exhaust diffuser with prominent flanged rectangular elbow, ribbed steel cladding and service stairs at the stack base. Keep them distinct, no extra chimneys. Through the middle behind the turbines stand the familiar pair of large silver cylindrical tanks with helical access stairs. Keep their lower shells unobstructed to tint for fuel. Add compact modern auxiliary cooler fan banks on a raised service skid beside them. At rear, modern three-storey control building, pale precast concrete and slate metal cladding, deeply inset continuous bands of dark teal glass, flat membrane roof, rooftop cooling and electrical units, parapets and rainwater drainage. The rear switchyard is a clear second point of interest: three oil-cooled finned electrical transformers, orderly busbars, ceramic bushings and cables connected to a prominent single splayed-leg lattice H power pylon with THREE hanging insulator strings across one crossarm like reference 2. Supported pipe rack along edge, four small utility stations flush with long edges at quarter points. Distinct, rich engineered detail at game camera scale. No hyperboloid cooling towers, no refinery columns, no combustion flames or smoke, no loading dock, no trucks, no people, no text or labels, no inset or alternative views.

## Second study · medium-blue turbines and four-storey control building

[Revised concept](power-v2.png) · [First study](power.png) · [Installed G1](../../../../../../art_source/industrial_cores/large/power/front.png)

The revised pair has stepped compressor sections, chamfered intake frames, silver combustion rings, external fuel lines and flared blue casings with broad reinforcing ribs. The control building has four glazed levels and a separate rooftop plant deck. The narrower teal G1 machines remain visible in the comparison gallery. Keep the two attachment stations per side at the original locations. The concept still shows surplus connection boxes. Preserve the removable rear stack and route each exhaust into its diffuser in the model.

The first study and the installed G1 front view were supplied in that order to built-in ImageGen. This revision was approved for modelling.

### Revision prompt

Revise the FIRST image, Project Rebirth gas power plant G2. Produce a single polished full-plant Blender Cycles style game asset concept image, same elevated orthographic three-quarter camera, rendered isometric miniature on a warm pale grey studio backdrop. Keep the entire 40 x 120 m slab, clean margin, foreground on lower left, far end upper right. Image 2 is the outdated G1 plant ONLY for comparison. We need to instantly recognize a generation upgrade from across the map.

Most important: completely redesign the TWO long parallel turbine trains in the open foreground. Change their physical silhouettes substantially. These are massive modern high-performance industrial gas turbines, visibly more sophisticated and higher capacity. Make the new machinery ~30% fatter, larger and taller above the service decks. Keep the turbines fully exposed. Their signature color is a rich clean MEDIUM COBALT BLUE enamel, with wide bright brushed aluminium trim, crisp ivory accents and recessed graphite seams. Replace the old teal ribbed drums and copper bands entirely. No turquoise. Each of the two matching turbine trains must be a distinct stepped horizontal machine on the same shaft, with clear large engineering features. From the front rectangular dark-louvred intake behind its new silver and blue surround, show a short tapered plenum, a stepped conical blue multi-stage compressor with a heavy bolted horizontal split flange and a few thick machined-silver reinforcement collars. Give the swollen central combustion case an impressive crown of silver angled burner heads and neatly routed curved stainless fuel lines, fine piping arranged in pairs. Distinct large flared medium-blue low-pressure turbine casing with sculpted cast axial gussets, contrasting polished silver joint faces, wide blue and silver exhaust collector, and a large blue generator with cream removable service panels at the end. Visible cooling manifolds and cabling, aligned service hatches, small condition-monitoring boxes. Give each machine its own broad foundation and yellow-railed access deck, narrow access gap between trains. Real grounded mechanical proportions, no sci-fi. Machinery is the visual focus and needs big recognizable shapes. No roof, no covers hiding the machines, no fan blades exposed to the air.

Second required change: Add one FULL additional storey to the rear cream control building beside the two tanks. It must clearly have FOUR occupied floors total, with FOUR distinct horizontal rows of deeply recessed dark glazed ribbon windows visible on BOTH facades, divided by thick cream concrete spandrels. A double door entrance on ground level and three complete floors above it. Keep the same footprint. Increase overall building height by a third. Keep flat roof with parapet coping, HVAC vents and drainage, dark graphite cladding at the stair end.

Preserve the first image's two tall red-and-white striped stacks, their bases and stairways, two cylindrical silver tanks with helical external stairs, auxiliary cooler bank, the three rear transformers and splayed steel H pylon with 3 suspended insulators and connected cables. Only two small utility hook-up boxes evenly spaced along each long edge at 1/4 and 3/4 positions. Make no other additions. Bright soft neutral daylight with detailed contact shadows. Both stack tips, pylon and all corners must be inside the landscape frame. No text, logos, people, smoke, additional buildings, inset views or split images.
