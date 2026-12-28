# Solvent Recovery & Purification G2 · TL6

[Approved mockup](hybrid.png) · [Blender overview](../../../../../../../art_source/industrial_cores/large/polymer/recovery-g2/Overview.png) · [Attached to Polymer Works G2](../../../../../../../art_source/industrial_cores/large/polymer/recovery-g2/Attached-G2.png) · [Godot working cycle](working-cycle.mp4)

The 40 × 60 m attachment reaches 39.10 m at the upper vapour pipe. Approved and installed on G2 Polymer Works. G1 retains its original model. Production rules are unchanged.

## Visual and connection checks

* Two striped recovery columns share a switchback stair with five through landings. Each overhead pipe feeds a separate pair of cooling banks. A common condensate manifold collects the lower outlets and supplies the three white receivers.
* The [gallery section](../../../../../../../art_source/industrial_cores/large/polymer/recovery-g2/Cooling.png) hides foreground equipment to show eight horizontal exchangers, four fin banks, two service walks and ten fans. Four return coolers on the outer side circulate water through the shells. These circuits are model details with no additional recipe inputs.
* The [glazed hall](../../../../../../../art_source/industrial_cores/large/polymer/recovery-g2/Hall.png) has three occupied floors with nine kettles, internal stairs and five louvred roof vents. The two lines enter below the glass. All 166 window cells passed the Blender opening check.
* The stock aisle is 3.60 m wide. The two 6 m racks hold 25 hard-hat pallets, 24 bottle pallets and 21 pellet baskets.
* The [five couplings](../../../../../../../art_source/industrial_cores/large/polymer/recovery-g2/Seam.png) use the installed core spacing. Blender checked flange vertices in all four positions, with a worst offset under 0.004 mm. The build also checks mesh contacts along the process path and clearance between the five service lines. These are geometric checks, not a flow simulation.

## Installation and verification

The Godot test loads the installed GLB on the southwest bay of the installed G2 core. It checks all five markers, material channels, glass, rotation axes, fixed pivots and stop/start behaviour for ten fans and four pump couplings. The preview video was captured from the identical staged GLB before installation. The installed asset passed the headless capture checks, process attachment tests, both 18-order Polymer Works checks and heat recovery tests. Close-ups temporarily hide the host to show the coupling side. The first and last shots show the full connection in place.

```sh
blender -b -t 7 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_polymer_recovery.py -- g2 build Overview Hall Pumps Cooling attached
BAY=art_source/industrial_cores/large/polymer/recovery-g2
REBIRTH_BUILDING_STAGE="$PWD/$BAY/stage" blender -b "$BAY/solvent_recovery_g2.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --script tests/oil_bays_capture.gd -- solvent-recovery-g2 check
AGENT_GODOT_WINDOW=1 godot --path . --script tests/oil_bays_capture.gd -- solvent-recovery-g2
```
