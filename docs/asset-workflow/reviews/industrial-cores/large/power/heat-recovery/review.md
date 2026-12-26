# Heat Recovery · TL3 · vertical boiler

[Selected concept B](variant-b.png) · [Alternate concept A](variant-a.png) · [Thermal rules](../../../parallel-production.md#installed-thermal-pipes)

![Steam generator and stepped economisers](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/standalone.png)

The 40 × 60 m block rises 33.99 m to the guardrail above the steam drum. Three tube banks sit behind the braced front of the boiler. The stairs connect each level to the upper gallery. Three lower exchanger housings step down towards the deaerator and feed pumps.

The front-right assembly uses the core’s existing chimney. Two insulated ducts carry the supply and return above the five service connections. The service flanges match the standard bay pattern in all four positions. The two chimney saddles are modelled and checked for the front-right position only.

![Core assembly](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/attached.png)

[Chimney connections](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/connections.png) · [Measured faces and bounds](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/checks.json)

## Front connections

Each exposed connection is at the centre of a 2 m tile, 30 m south of the block origin. The red-banded steam connection matches the raised steam pipes. Steam carries heat through this single connection. The gas connection reserves space for CO₂ or separately processed supercritical CO₂.

| Connection | Band | X | Height |
|---|---|---:|---:|
| Water in | Blue | −17 m | 0.65 m |
| Steam with heat out | Red | −5 m | 3.08 m |
| Water out | Orange | −1 m | 1.05 m |
| CO₂ or sCO₂ out | Teal | 3 m | 0.80 m |
| Other exhaust out | Graphite | 7 m | 1.05 m |

![Feed and product pipes](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/ports.png)

[Block](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/heat_recovery.blend) · [Assembly](../../../../../../../art_source/industrial_cores/large/power/heat-recovery/attached.blend)

Keep both files together under the power plant directory so the relative links to the core and lighting remain intact. The attachment and both production modes are installed. The runtime inlet tapers to the low 0.35 m water main. The remaining ports retain the review heights. The upper duct kit matches all four bays.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/heat_recovery.py -- standalone ports connections attached
```
