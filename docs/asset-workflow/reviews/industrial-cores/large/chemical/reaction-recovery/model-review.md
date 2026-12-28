# Reaction & Recovery · B2 · TL4

[Editable Blender model](../../../../../../../art_source/industrial_cores/large/chemical/reaction-recovery/reaction_recovery.blend) · [Visual review](../../paths.html#chemical-plan) · [Approved concept](b2.png)

Installed at TL4. Both Chemical Plant grades support this attachment in any bay. Its two jobs can run all 41 plant orders. Five acid, four reagent and two G3 solvent recovery orders run 50% faster. The attachment uses the same four-worker crew and construction bill as the other chemical attachments.

## Compared with B2

The 40 × 60 m slab carries a 16 × 48 m glazed hall on its left. A rooflight runs along the crown of the curved standing-seam roof. Both eaves have gutters and downpipes. Four red reactors and their drives sit behind recessed glazing. Two levels of walkways connect to the interior stairs.

Three additional ivory tanks with oxide-red shoulders stand outdoors on a shared platform 5.38 m above grade. Their separate overhead pipes meet a common return behind them. The two-tier exchanger rack has an extra stair for access. Two receivers feed the front pumps by separate pipe runs. The rear of the hall has louvres, protected switchgear and a covered service door. The highest point is 26.14 m.

## Connections

The mockup stacks the five couplings. The built version uses the standard horizontal service station. From front to rear the runs terminate at the first exchanger, the three outdoor vessels from east to west, and the absorber. Each flange meets the plant at 1.52 m above grade on 1.057 m centres. The inlet to the exchanger rises before it reaches the lower platform.

The dark green absorber steps down in diameter from 8.96 to 7.88, 6.84 and 5.72 m. Three progressively smaller maintenance galleries connect to the stair tower. The outdoor bank returns to the second section on its own low pipe.

[Pipe bridge](../../../../../../../art_source/industrial_cores/large/chemical/reaction-recovery/Bridge.png) · [Roof-off trace](../../../../../../../art_source/industrial_cores/large/chemical/reaction-recovery/Routes.png)

Follow the indoor reactors from front to rear. Each has one overhead line passing through its own sleeve in the solid wall panel. The first two enter separate nozzles on the third section. The third enters through the dome and the fourth through the side of the top section. Blender checks each branch against all four reactors and tests the four lines for cross-connections. They carry no independent game inventories. Recipes use the plant inventory.

## Verification

- Blender checked 368 inset lights, verified the footprint and measured five pairs of flange rings at every bay on both grades.
- The editable scene has 539,916 triangles before bevel evaluation. The export carries 73 meshes with packed finishes and separate transparent wall and rooflight meshes.
- Godot loads the installed GLB through the Reaction & Recovery catalogue entry and uses the normal work clock.
- All 160 port placements matched. Four agitator couplings and two pump drives loop over four seconds. The test covers idle, running, disabled and resumed states.
- Single-attachment previews use the southwest bay. Four-attachment captures use the northeast bay. The glazed hall shows the red reactors in close views. The barrel vault and the three red lids identify the attachment at site scale.

## Reproduce from the project root

```sh
src=tools/blender/industrial_cores/large
bay=art_source/industrial_cores/large/chemical/reaction-recovery
blender -b -t 6 --python-exit-code 1 --python "$src/build_reaction.py" -- build audit Overview Process Front Hall Tanks Rear Lines Bridge Routes G1 G2 Mounted Coupling Interface
REBIRTH_BUILDING_STAGE="$PWD/$bay/stage" blender -b "$bay/reaction_recovery.blend" -t 4 --python-exit-code 1 --python "$src/export_core.py"
cp "$bay/stage/reaction_recovery/reaction_recovery_g1.glb" assets/buildings/reaction_recovery/
godot --headless --path . --import
godot --headless --path . --script "res://$src/check_reaction.gd"
AGENT_GODOT_WINDOW=1 godot --path . --script "res://$src/check_reaction.gd" -- render
AGENT_GODOT_WINDOW=1 godot --path . --script res://tests/oil_bays_capture.gd -- chemical_plant_g1 chemical_plant_g2 reaction
```
