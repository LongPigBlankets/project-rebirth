# Particulate filters — recovered source and current material pass

Owner request, 7 November 2026: build and iterate the remaining non-agricultural, non-military modules. This pass recovers four pre-existing filter designs. It uses no paid concept generation and installs no assets.

The archived builder comes from commit `025b198d7462e910fbc459494b858c58aa6ebd76`, preserved under `art_source/recovered-pilots/particulate_filter/`. The live builder was an unimplemented pilot stub. The archived source remains unchanged; the restored and repaired source is `tools/blender/particulate_filter_builder.py`.

## Current design

- G1: masonry baffle/settling collector in an iron cage, with a supported wooden service deck, sheet-metal lid and cleaning doors, a sloping sheet-metal dust hopper below the refractory shoulder and gravity discharge.
- G2: twin cyclones with tangential inlets, a shared dust hopper, connected clean-gas header, rapper and ground-accessible instrument enclosure.
- G3: two-compartment baghouse, supported service decks and ladders, hopper-to-screw boots, airlock, sheet-steel service lid and external electrical conduit.
- G4: narrow electrostatic-precipitator casing under a wider supported high-voltage service deck, collecting plates, transformer/rectifier, rappers, heated hoppers, enclosed dust auger and airlock. The casing is 2.6 m across X to distinguish its stepped profile from G3; the internals, hoppers and inlet transition are fitted to it.

All four retain the registered 3 × 3 tile footprint, west/east gas ports at 0.45 m, south dust port at 0.8 m, technology levels and named articulated groups. They remain articulated rest geometry, with no operational animation or recipe claim. The original brief describes G1 as a low chamber, whereas the recovered authored source uses an upright masonry hopper/cage. That historical difference is explicit here; the source was recovered rather than represented as a new exact transcription of the old prose.

## Repairs and material decisions

The recovered source had 16 cm dust-port gaps, missing service-access/support attachments and G3/G4 paint only above the fixed close-view cameras. This pass closes the joins at `port_back`, adds recessed slab channels at low gas connections, extends G1’s raft to 5.9 × 5.9 m within its footprint to support the recovered stair treads, supplies physical access and supports, connects hopper outlets to the dust handling, and carries restrained protective enamel down onto the hopper shells. Thresholds and budgets are unchanged.

Shared industrial textures now bind forged iron, reclaimed sheet, concrete, dark alloy, rough sheet steel, satin steel, enamel and coated cabinets as appropriate. The unheated G1 sheet lid, doors and dust hopper use reclaimed sheet. The chamber remains masonry; the metal hopper is carried below its refractory shoulder. G2 cones/ducts and G3 unpainted body panels use rough sheet steel. Narrowing G4's process casing and increasing the transformer equipment profile changes the actual silhouette rather than relying on colour alone.

Independent review identified G1's shoulder-bearing and door-jamb gaps and G2's access-deck and rapper-support gaps. The current source includes physical bearing beams, jamb frames and corrected bracket attachment points. The final independent verdict is recorded separately by the reviewer.

## Engineering references and limits

The [EPA cyclone overview](https://www.epa.gov/air-emissions-monitoring-knowledge-base/monitoring-control-technique-cyclone) supports the cylinder/cone, tangential inlet, axial clean outlet and dust-hopper arrangement. The [EPA precipitator chapter](https://www.epa.gov/sites/default/files/2020-07/documents/cs6ch3.pdf) describes dust removal by screw conveyors or pneumatic systems; the enclosed G4 auger is used to connect the two low hopper throats to the central airlock. These references inform the visible mechanism; the model is not a certified fabrication design.

The fixed game close-view camera crops the tops of the taller grades. Strategy and ladder captures, supplemented by full-height Blender SW/NE/top views, are required to review the whole machine. Successful imported contract tests do not establish a complete collision proof or production balance.

The full G1–G4 ladder still needs a deliberate G4 design decision: its strategy silhouette differs from G3 by 19%, below the unchanged 20% minimum. It remains an unapproved draft. The contiguous G1–G3 prefix is checked separately, with every predecessor included, under the established incremental-ladder protocol. Final artifact paths, hashes, validation results and outstanding limitations are recorded in `manifest.json`. No `.blend` is installed or committed; editable sources remain in staging.
