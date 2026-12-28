# Salts & Alkalis · TL4 · A2

The 40 × 60 m attachment is installed on both Chemical Plant grades. The source and the two linked Chemical Plant scenes are in [the Blender folder](../../../../../../../art_source/industrial_cores/large/chemical/salts-alkalis/). It supports two concurrent jobs and all 41 orders. Four lithium salt and four alkali recipes run 50% faster. The inlet to the press is unchanged.

## Compared with [A2](a2.png)

The central stainless vessel has a 12 m rim above the paving. I used a 10 m diameter to preserve the broad opening in the approved image and leave room for a three-paddle agitator beside the stream. A braced elevator feeds an open steel chute. Powder falls about 2 m from its lip to the liquid. The lower hopper at the front fills sacks independently.

The two green brine tanks and two membrane banks occupy the left side. Three crystallisers drain to individual separators and share a rear condenser. The red filter press discharges above a solids skip. The switchgear room has inset transparent windows, a standing-seam roof and rainwater downpipes.

## Pipe checks

All five service pipes start at the plant face at 1.52 m height with 1.057 m spacing. From front to rear they reach the filter press, bagging hopper, mixer, eastern separator and condensate receiver. These are physical routes for the model. The recipes still use the shared plant interface.

The Blender build checks each run against its own flange and destination mesh and rejects intersections with other runs or unintended equipment. It checks the brine feeds, membrane returns, crystalliser manifold, separators, vapour connections and condenser receiver. The largest measured difference between paired flange vertices was 0.003815 mm across the four bays on both grades.

## Work cycle

The 24 fps action loops every four seconds. The drive turns the paddles at 15 rpm. The surface follows the agitator and 32 groups of grains travel down the trough before accelerating into the liquid. The return to the elevator happens while each group is hidden.

The headless Godot check loads the installed Salts & Alkalis GLB using the live building definition. It checks the work clock, 81 meshes with packed finishes, transparent glass, 160 port placements and 480 samples across a full cycle. It also checks that the paddles pause and airborne salt and impact ripples disappear on idle, disabled, damaged, destroyed, non-production and construction states.

## Rebuild the staging copy and test the installed model

```sh
src=tools/blender/industrial_cores/large
bay=art_source/industrial_cores/large/chemical/salts-alkalis
blender -b -t 6 --python-exit-code 1 --python "$src/build_salts.py" -- build Overview Mixer Feed Rear Lines G1 G2 Mounted Coupling Interface movie
REBIRTH_BUILDING_STAGE="$PWD/$bay/stage" blender -b "$bay/salts_alkalis.blend" --python-exit-code 1 --python "$src/export_core.py"
godot --headless --path . --script "res://$src/check_salts.gd"
```
