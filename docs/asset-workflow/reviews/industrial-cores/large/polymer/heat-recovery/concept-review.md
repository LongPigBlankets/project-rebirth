# Heat Recovery for Polymer Works · TL4 layout

[Outer elevation](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery/Side.png) · [Core connection side](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery/Study.png) · [G1](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery/Plant.png) · [G2](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery/Plant-G2.png) · [Blender study](../../../../../../../art_source/industrial_cores/large/polymer/heat-recovery/study.blend)

The tower, drum, three exchanger banks, pumps and control cabin come from the gas power plant. The two insulated vessels on the outer edge buffer the hot and cool sides of the loop. They take the space used by the gas plant's exhaust bridges. The polymer version would circulate heat internally through the shared manifold without selling steam or requiring a separate exhaust connection.

The assembly measures 40 × 60 m and reaches 33.99 m. The five flange positions matched all four mounting positions on each core grade to within 0.01 mm in Blender.

## Installed operation

[Installed G1](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g1-installed.png) · [G2 equipment detail](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g2-recovery.png) · [Compare orders](../../paths.html#polymer)

One automatic TL4 block takes a bay on either core grade. With three production attachments the plant can run eight orders. Both pump couplings move when a job is active. Incomplete, disconnected, disabled and damaged blocks that cannot operate provide no saving.

All production slots on the same plant receive a 25% reduction in process heat and electricity. Fractional utility consumption is charged at completion. A batch that normally needs 80 kWh and 0.5 units of low heat costs 60 kWh and 0.375 units with recovery. The electricity saving abstracts avoided cooling and heating loads. Feedstock, filters and catalysts are unchanged. Independent presses and distilleries pay full cost.

Sixteen orders require low heat or better for separation, stripping, concentration or drying. Two dry compounding lines use internal electric heating alone. The electricity rates in the comparison assume one batch per hour. Faster lines consume more batches per hour. The same principle applies to electric arc melting and graphite production. The internal heating is included in the batch's electrical charge. Externally supplied heat still has to be generated, for instance by a firebox or an electric resistance kiln.

## Rebuild

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/polymer_heat_study.py -- export
blender -b art_source/industrial_cores/large/polymer/heat-recovery/study.blend -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --import
godot --headless --script tests/polymer_heat_test.gd
python3 tools/review_oil_routes.py
```
