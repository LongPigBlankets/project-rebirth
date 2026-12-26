# Alloying Chamber G2 · TL5+

[Approved concept, upper right](concept.png) · [G1](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g1/steelmaking.png) · [G2](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g2/steelmaking.png) · [Fitted to the G2 core](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g1/east_melt2.png)

The [converter](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g2/converter.png) has a faceted capture hood with an open inspection sector, an oxygen lance and a duct to the filter house. The [twin-shell electric arc furnace](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g1/east_melt2.png) uses a shared 15 m head with three electrodes. Both taps feed a common runner towards one ladle lift. The lift discharges into the top of the converter, which taps into a separate channel sloping down to the return port. The [alloy station](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g1/east_melt2.png) meters three additions into a shared line above the scrap track.

The design restores the complete twin-girder crane from G1 with both runways at the higher elevation. The recessed receiving ladle and all five couplings stay in the same positions. The sixth port returns liquid metal to the core at 6.27 m. The isolated study has its ports on the right. The mounted scene mirrors the yard east to west for the front-right socket.

## Geometry checks

* 40 × 60 m and 36.632 m above grade, with a 12 × 20 m opening to the receiving well.
* [Molten transfer](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g1/east_melt2.png) falls 468 mm before the spout. Clearance above the ladle rim is 328 mm.
* [Connection profile checks](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g2/mounted_steelmaking.json) compare four flanges, the lower iron feed and the new upper return on both sides of the joint through four quarter turns. The largest deviation is below 0.004 mm.
* [Source geometry](../../../../../../../../art_source/industrial_cores/large/metals/attachments-g2/steelmaking.json) has 387,604 triangles before bevels. This is a static operating pose. Crane travel, animation and game performance are outside this review.

Rebuild from the repository root with `blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/metal_bays.py -- steelmaking_g2 mounted_steelmaking_g2`.
