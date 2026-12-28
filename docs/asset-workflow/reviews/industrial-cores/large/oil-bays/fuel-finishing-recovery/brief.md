# Fuel Finishing & Recovery · TL4

This 40 × 60 m (2,400 m², 20 × 30 tiles) petroleum refinery attachment serves either core grade. Its two slots target a 50% speed bonus on six [existing orders](../../paths.html#proposal-fuel-finishing-recovery). The equipment should distinguish two processes at game zoom.

- Finish light and medium fractions in a compact naphtha column and diesel hydrotreater. Pair the fixed bed with an exchanger, separator, return line and recycle compressor. Provide separate finishing equipment for kerosene and mineral lubricant. See [AIChE’s process overview](https://publications.aiche.org/cep/2021/october/overview-hydrotreating).
- Recover stale diesel and stale naphtha in separate closed tanks, with a visibly accessible filter bank and dedicated waste drain. Show a route from filtered naphtha to hydrogen treatment. Keep the diesel polishing loop separate. [Parker’s fuel polishing reference](https://www.parker.com/content/dam/Parker-com/Literature/Racor/Racor_Fuel_Filtration_P510MAM_Fuel_Polisher_RSL0151.pdf) illustrates the pump, separator and filter functions. Product yields are game abstractions.

## Layout and finish

Keep the highest piping below 40 m. Centre the pivot at grade, front at −Y. Reserve the middle of the right edge for the shared covered 4 × 6 m station. Five flush pipe faces at X 20 m, Z 1.52 m and Y −2.114, −1.057, 0, 1.057 and 2.114 m. Preserve space for four operators, a clear front approach, step access to the filter heads and local controls about 1.1 m high. Route pipework above aisles on supported steel racks.

Use the [previous bay](../../../../../../../art_source/industrial_cores/large/oil_bays/distillation-heater.png) for scale and finish. Use ivory jackets, brushed metal, oxide red reactor bands, teal separation equipment, steel framing, safety rails, concrete bunds and drains. No occupied hall. Drain the ribbed station canopy inwards. Allow for running fan and compressor motion, parked when idle. Avoid vacuum towers, coking frames, spherical gas storage and road loading bays.

A brings broad recovery tanks forward with a raised treatment train behind. B places horizontal recovery vessels down one side and a low compressor and filter court in front. Both are concept studies. Validate geometry, paths, station, costs and working motion after selection.

## Selected B · Blender review

The [editable source](../../../../../../../art_source/industrial_cores/large/oil_bays/fuel_finishing_recovery.blend) has 529,168 source triangles and spans X −20 to 20 m, Y −30 to 30 m and Z 0 to 30.716 m. The four fan rotors, two transfer pump couplings and compressor coupling each moved and returned to their start transforms in a 96-frame loop at 24 fps.

Builder review against the selected concept and the neighbouring distillation bay covered front, rear, treatment and pump views. The red reactor gained a fourth service landing. The five filter housings shown in B split into two separately fed banks. The compressor return clears both liquid outlets. The cooler frame spans the condenser ends and the stabiliser line enters beside the ladder. The only roof is the existing pitched station canopy. The model has no enclosed rooms or windows.

The [preview](index.html#fit) loads a staged GLB alongside the installed G1 and G2 petroleum cores, using the existing Cracking & Coking placement dimensions. Measured flange centres matched all 160 target positions with 0.037 mm maximum error rounded up. The installed model also passed the production, animation and port tests for both core grades.

## Pipework revision

The suction and discharge runs are continuous 816 mm and 514 mm outside diameters between fittings. The white suction line rises to 7.65 m above grade. Each end has a tapered neck and bolted flange. Filter discharge and sump pipes now maintain their separate 384 mm and 216 mm diameters at the joins. See the [isolated trace](index.html#pipes) and [plant audit](../../pipework/index.html).
