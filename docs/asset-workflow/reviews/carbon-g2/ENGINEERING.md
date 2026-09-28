# Pure Carbon Source G2

Appearance candidate following owner approval of the extended G1 vat. G1 remains preserved, including its coal/dust animation.

## Material interfaces and upgrade

| Interface | Tile / edge | Height | Function |
|---|---|---:|---|
| supply | [1,0] north | 0.8 m | Open receiving hopper for a bulk chute, feeding an enclosed powered elevator |
| carbon | [1,2] south | 1.2 m | Ambient covered carbon chute after receiver and airlock |
| electricity_in | [0,2] west | 1.05 m | Mill, elevator, fan, feeders and electric sweep heater |
| nitrogen_in | [2,0] north | 0.45 m | Replenished inert gas for blanket, pulse cleaning and pressure transfer |

The first two interfaces and 3×3 tile / 6×6 m footprint match G1 exactly. The additional utilities are declared in the ladder contract. G2 needs 8.2 m headroom, compared with G1's 4.8 m. These are explicit requirements for future placement/upgrade integration; this appearance pass does not implement a new live upgrade or recipe.

G1 already has the north bulk port, but its visible tray is manually accessible, not a certified sealed coupling. Current G1 recipes accept coal and charcoal. The G2 scoped brief permits coal, charcoal, coke and carbon feed; this describes candidate capability, not new live recipe acceptance. Purity must come from feed specification or a separate chemical process: milling does not remove ash or turn coal into battery-grade graphite.

## Flow and support decisions

A continuous sloped intake floor reaches the open front of the elevator boot. The powered elevator raises feed to the raw bin; gravity then takes it through a rotary feeder into the mill. A dynamic classifier rejects oversized particles internally. Sweep gas carries fines to the elevated collector. Its rotary airlock discharges through a flexible sleeve into the weighed silo. A second flexible sleeve leads to the separately supported pressure transmitter.

The collector and clean-side fan sit on an independent, braced tower. The silo is supported at three load-cell mounts; flexible sleeves and flexible blanket tubing avoid rigidly bypassing those cells. The fan draws the process stream through the filter and recycles it through an electric heater to the mill inlet. Nitrogen arrives through a real external utility port; there is no ornamental unlimited bottle supply.

The internal pressure line ends at a vented receiver. A separate vent returns carrier gas to the collector; an airlock and enclosed metering outlet deliver to the ambient south chute. This prevents implying that a pressurised injection pipe can connect directly to an open neighbour.

Cartridges are serviced through the top lid using external maintenance access/lifting equipment. The module does not pretend to provide a walkable high-level platform or ladder that is absent from its geometry.

## Materials and motion

Satin steel vessels; darker alloy drives and frame; rough sheet-metal housings and cabinet; restrained polished fittings; metallurgy-blue enamel on classifier, silo band and filter access/lid. Shared concrete matches the other updated modules. Paint replaces silo faces rather than adding a second intersecting shell. Existing shared finishes are explicitly allowed for carbon_sources; no new texture family was invented.

The enclosed mill, classifier, fan and valves are static external geometry in this candidate. G1's open coal-dust effect is deliberately absent: G2 collects dust. Working G2 process animation, recipe utilities, pressure cycling and interlocks are separate runtime work. Named geometry is not evidence of moving internals.

## Engineering references

- [Gebr. Pfeiffer MPS vertical mills](https://www.gebr-pfeiffer.com/en/products/mps-vertical-roller-mill): grinding, classification, drying, enclosed mill and externally serviced machinery.
- [Pfeiffer coal-grinding system description](https://www.gebr-pfeiffer.com/fileadmin/downloads/Generic_Press/ZKG_201403_MPS_mills_for_coal_grindingEN.pdf): collected product, rotary feeding and inerting practice.
- [Schenck iron and steel pneumatic conveying](https://www.schenckprocess.com/data/en/files/220/bvp2098gb.pdf): carbon handling, filtered receivers and pressure conveying vessels.

These support the mechanism choice, not a process safety certification or exact throughput sizing.

## G2 connection revision

Owner feedback identified poorly seated pipes at the left receiving corner. The elevator discharge now leaves its enlarged head horizontally, falls through a sloped run and a smooth elbow, then enters the raw-bin lid vertically. The lower transfer leaves the rotary feeder vertically and enters the mill radially. Hollow socket necks and bolted flange rings define both ends. The classifier and collector duct ends receive the same treatment, with the classifier neck ending before its elbow and the nearby frame moved 70 mm clear.

Six equipment-neck contacts are verified in each LOD in addition to the selected-route intersection audit. Both external material docks and the overall site/height contract are unchanged. Previous G2 v9 remains available for comparison.
