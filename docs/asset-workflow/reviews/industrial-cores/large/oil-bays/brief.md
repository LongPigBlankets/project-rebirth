# Petroleum and petrochemical attachments

These TL4 layouts assemble existing industrial equipment on the approved refinery bay slab. They use the same geometry on TL6 cores at twice the operating speed. Each 40 × 60 m yard has an outer staff aisle, four operator positions, two independent jobs and an inner 4 × 6 m transfer station. The five 296 mm radius flanges sit at X 20 m, Z 1.52 m and Y −2.114, −1.057, 0, 1.057 and 2.114 m. Keep equipment under 40 m. Preserve steel, pale insulation, painted service bands, caged access ladders, yellow rails and the working air cooler drives.

* Cracking & Coking handles heavy feeds on a Petroleum Refinery. Pair the coke drums, distinguish the cracking vessels and keep the overhead return lines visible.
* Crude & Vacuum Distillation specialises in five crude cuts and vacuum separation.
* Fuel Finishing & Recovery specialises in naphtha, kerosene, diesel and lubricant.
* Steam Cracker handles naphtha and ethane on a Petrochemical Plant. Use two teal-framed double-flue radiant heaters and a staggered separation train.
* Reformer handles syngas, hydrogen and aromatics on a Petrochemical Plant. Use a blue-braced heater with three slim 1.44 m flues on a common header, parallel gas purification vessels and shift equipment.

* Gas Treatment & Purification uses layout B. Eight beds in two banks feed a gas recovery train, with a dual compressor skid and six cooling fans.

* Synthesis & Finishing uses layout B with straight stair flights between the tanks, a glazed reactor hall and two columns. It specialises in both alcohols, lubricant and solvent.

Keep crude distillation on the Petroleum Refinery. Keep the original standalone equipment and recipes. The [original review](initial.html) records the first layouts. The [installation review](index.html) compares them with the revised models on both core grades.

## Revised layouts

Keep the coke cutting frames below 40 m and the discharge cones clear of the pit. Connect the pit to the kiln with a covered transfer. Give the catalyst loop a visible riser and the hydrogen circuit a compressor. Keep the two Steam Cracker heaters and connect their quench coolers to a separate header. Keep six purification vessels on the Reformer. Separate the front series of three naphtha reactors from the shift and purification equipment.

Keep all five station ends on their original centres. Connect them to visible supply and return pipes. Preserve the authored metallic and roughness values in UV0 for the seven attachments. The exporter reserves vertex alpha on opaque surfaces for the texture family. The game projects shared texture maps onto each moving part and applies grain, rain and lighting. Keep the nominal roughness from the oil kit even when a procedural coating drives the preview. All seven models use working fan and coupling pivots and a shared production clock. Fuel Finishing & Recovery, Gas Treatment & Purification and Synthesis & Finishing operate without burners. Only Cracking & Coking has a rotary kiln.

## Rebuild

Build the five yards from the project root. Run the fitting pass on the new geometry before exporting. The fitting pass leaves previously fitted sources untouched. The review records the [join decisions](../pipework/findings.csv).

```sh
p=tools/blender/industrial_cores/large
a=art_source/industrial_cores/large/oil_bays
work=$(mktemp -d)
blender -b -t 5 --python-exit-code 1 --python "$p/oil_bays.py" --
blender -b -t 5 --python-exit-code 1 --python "$p/audit_pipework.py" -- "$work/pipes.json" oil_bays/
blender -b -t 5 --python-exit-code 1 --python "$p/fit_pipework.py" -- "$work/pipes.json" "$work/originals"
for name in cracking_coking steam_cracker reformer distillation fuel_finishing_recovery gas_treatment synthesis_finishing
do
  blender -b -t 5 "$a/$name.blend" --python-exit-code 1 --python "$p/export_core.py"
done
godot --headless --import
godot --headless --script tests/oil_bays_test.gd
AGENT_GODOT_WINDOW=1 godot --script tests/oil_bays_capture.gd
```
