# Catalyst Preparation · TL4

[Approved concept A2](a2.png) and [Blender overview](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Overview.png). The 40 × 60 m attachment is 22.235 m high. The TL4 bay is installed on [G1](../../../../../../../art_source/industrial_cores/large/oil_bays/chemical_plant_g1-catalyst.png) and [G2](../../../../../../../art_source/industrial_cores/large/oil_bays/chemical_plant_g2-catalyst.png). It provides two parallel jobs and accepts all 41 Chemical Plant orders. The eleven catalyst recipes across nine families run 50% faster in this bay. The provisional 72-hour construction bill follows Blending & Formulation.

## Plant fit

[Chemical Plant G1](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Attached-G1.png) · [G2](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Attached-G2.png) · [Mounted detail](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Mounted.png) · [Joint cutaway](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Coupling.png) · [Service aisle](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Interface.png)

The renders show the southwest bay. The station mates at 1.52 m above grade with five connections spaced 1.057 m apart. Blender checked the actual 24-sided flange rings in four locations on both plant grades. The worst of 40 offsets measured 0.003815 mm. The joint cutaway clips the two canopies to show the mating faces. The service aisle camera clips the foreground cargo.

From front to rear the five services reach the round polishing vessels, enclosed pellet line, kiln jacket, press power pack and rightmost mixing tank. Mesh checks confirm endpoint contact and separation between the five routes. The inlet through the pellet room uses a wall sleeve clear of the guardrail. The two polishing vessels have their own returns.

The headless Godot check loads the installed model using the 20 × 30 tile Catalyst Preparation mask. All 160 marker comparisons passed across both grades, four locations and four rotations. The test checked 70 meshes with packed material data, the original vertex colours on two ISO tanks, eight shelf groups and a 10-second clip with kiln rotation and two oscillating screens. The game clock drives the clip only while working. The test verifies the idle pose, motion, stopping, restarting and wraparound.

## Match to A2

- [Horizontal kiln](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Kiln.png). The eight ivory sections, oxide red inspection hatches and two teal cyclones follow A2. A sealed hood sends product out to the side so it clears the motor and gearing. The front grille closes the exposed end.
- [Press gallery](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Presses.png). Four stainless mixing vessels feed two filter presses. Covered chutes descend behind the glazed shaping room. The floor above the pellet mills has folded roof seams, four raised vents and rear drainage. All 18 panes passed the inset and line-of-sight test.
- [Storage](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Storage.png). The revised [two-bank layout](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Banks.png) has five levels of four pallets per bank, giving 40 visible positions. Both Ziegler–Natta tanks use the existing cargo GLB at the original size. They rest end to end on the front apron, separated by 0.46 m. The aisles measure 3.50 m behind the tanks and 3.49 m between banks. The drain sits in the aisle clear of both tank frames. Godot checked the exported deck positions, ground heights and tank spacing. These are visual changes only. The other eight groups reuse mesh geometry from the Blender icon scenes. The builder removes the projection shear from castings and uses physical materials in place of the illustration shaders. Platinum plates, vanadium cubes and alumina pellets occupy the top shelf. The clear bins and pallet supports are new. The continuous paved aisle replaces the gap in the concept.
- [Plan](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Yard.png) · [Reverse](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Rear.png) · [Pipe side](../../../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/Lines.png).

## Reproduction

Run from the project root. Keep both Chemical Plant sources in their existing folders for linked scenes.

```sh
tools=tools/blender/industrial_cores/large
bay=art_source/industrial_cores/large/chemical/catalyst-preparation
blender -b -t 6 --python-exit-code 1 --python "$tools/build_catalyst.py" -- build Overview Storage Banks Yard Rear Lines Presses Kiln G1 G2 Mounted Coupling Interface
REBIRTH_BUILDING_STAGE="$PWD/$bay/stage" blender -b "$bay/catalyst_preparation.blend" -t 4 --python-exit-code 1 --python "$tools/export_core.py"
cp "$bay/stage/catalyst_preparation/catalyst_preparation_g1.glb" assets/buildings/catalyst_preparation/
godot --headless --path . --import
godot --headless --path . --script "res://$tools/check_catalyst.gd"
```
