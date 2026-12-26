# Polymer Works · independent concept review

**Decision — build the owner-approved [stepped core](../../production-module-pass/polymer-works/stepped-core.png)** and use the [equipped view](../../production-module-pass/polymer-works/stepped-general-plastics.png) to check the four attachment positions. Both show twelve countable domes. The steel loops and descending tank heights distinguish the plant at a distance. Keep the gabled loading hall on the left, the pumps and stairs on the right, and the glazed control booth beside the front door.

## Engineering and readability

- Use two unequal pairs of jacketed risers with curved crowns and closed lower returns through the circulation drives. Tie cooling branches to headers and route the high separator's lower discharge to a receiver. [Chevron Phillips Chemical](https://www.cpchem.com/what-we-do/licensing/polyethylene-technology) documents dual-loop polyethylene production. [SOCAR Polymer's installation account](https://socarpolymer.az/uploads/files/Newsletter/2017/EN-Newsletter-October.pdf#page=16) explains circulation and cooling. The twelve vessels are a game abstraction for buffers and dosing. The loop silhouette represents polyolefin equipment, not a literal process for every resin.
- The approved image leaves little maintenance space. Use extra depth between the ranks and a side aisle for access to the rear gauges and top fittings. Place the low manifold outside the entrance swing and loading lane. Resolve the switchback stair at both decks with openings in the guardrails. Keep structural steel clear of the warehouse ridge light.
- Starting geometry to check in the model is four 1.4–1.5 m diameter tanks abreast at about 1.9 m pitch, with successive overall heights around 2.4, 4.9 and 7.5 m. Keep the loop crowns well above the rear row. Test at the strategy camera, including the normally hidden side. The twelve individual tops should survive the silhouette test.

## Game fit

A 14 × 32 m core occupies 7 × 16 tiles. Two 16 × 16 m bays per long side fit a 25 × 25 tile plot with 10 m front and 8 m rear aprons. For direct mounting put the two spare 2 m strips on the outer edges. A service aisle between the core and each wing needs bridging pieces. The direct matcher in [industrial_modules.gd](../../../../../scripts/industrial_modules.gd) requires adjacent cells with compatible transport, polarity, direction and height.

Example inward-facing sockets use core-local Blender coordinates, with +Y north and bank faces at X = ±7 m. Dimensions follow [buildings.json](../../../../../data/catalog/buildings.json) and [process_ports.json](../../../../../data/catalog/process_ports.json).

| Position | Machine | Rotation | Core Y | Machine coupling | Height |
| --- | --- | --- | --- | --- | --- |
| Left rear | Mixer G1 | 0° | +9 m | mix_out | 0.65 m |
| Left front | Granulator G1 | 180° | −9 m | slurry_in | 0.65 m |
| Right rear | Process Column G1 | 180° | +7 m | fraction_out | 0.65 m |
| Right front | Condenser G2 | 0° | −7 m | gas_in | 0.45 m |

The 6 × 6 m condenser is set 1 m north of the front bay centre. The 12 × 12 m column sits against the inner bay edge. Expose separate fluid paths for liquid and vapour. The G3 thermoplastics order returns condensate to the granulator, and phenolics route from the column into the mixer. Both must cross the plant. A host manifold would need to represent those paths. The six-order layout in the brief is equipment coverage, not an existing gameplay link. G2 mixers and granulators exceed the 16 m bay and need an expanded site.

This review covers the concept and catalogue geometry. Measured clearances and endpoint positions remain for the separate model review.
