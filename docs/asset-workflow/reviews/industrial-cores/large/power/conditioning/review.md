# Multi-Fuel Conditioning Block · TL3

[Approved A](variant-a.png) · [Alternate B](variant-b.png) · [Fuel rules](../../../parallel-production.md#multi-fuel-conditioning-block--tl3)

One 40 × 60 m block serves the entire plant. Select a completed Gas Power Plant, choose **Conditioning** for a free bay, then enable the desired fuel grades at the core.

![Variant A in the front-right bay](../../../../../../../art_source/industrial_cores/large/power/conditioning/attached.png)

The two front compressors feed the left separator and filter train. The right side has a liquid pump set, two buffer tanks, an exchanger and a vaporisation skid. The central rack carries the thermal lines above the service aisle. The two front inlet faces are 0.8 m above grade. The simulation draws fuel from the existing production inventory.

The lower five courses of each buffer tank share the freight tank material for the active good. The front tank shows the largest contribution and the rear tank shows the next largest, combining different grades of the same fuel. Pure loads repeat one colour. Idle shells are grey. The example shows 60 Methane and 40 Fuel Gas G2, supplying 4,800 kW on a G1 core at full condition. The plant's water tanks stay grey.

[Block](../../../../../../../art_source/industrial_cores/large/power/conditioning/fuel_conditioner.blend) · [Linked assembly](../../../../../../../art_source/industrial_cores/large/power/conditioning/attached.blend) · [Close view](../../../../../../../art_source/industrial_cores/large/power/conditioning/detail.png) · [Measurements](../../../../../../../art_source/industrial_cores/large/power/conditioning/checks.json)

![Service manifold](../../../../../../../art_source/industrial_cores/large/power/conditioning/connections.png)

The Blender check compares the 24 rim vertices of every connection on both sides of each seam. All four bay transforms use the same five 592 mm diameter faces at 1.52 m elevation and 1.057 m centres. Both west bays rotate the attachment 180°. Keep the source files in the same relative folders as the plant.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/fuel_conditioner.py -- standalone connections detail attached export
godot --headless --path . --import
godot --headless --path . --script res://tests/fuel_conditioner_test.gd
```
