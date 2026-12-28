# Extrusion & Granulation G2 · TL6

[Approved A3](a3.png) · [Model](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Overview.png) · [On Polymer Works](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Plant.png) · [Godot preview](working-cycle.mp4)

Installed after owner approval. Polymer Works G1 retains two extrusion lines. G2 selects the three-line model automatically. Both keep two order slots and the same recipe rules.

## What changed from G1

The [three lines](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Lines.png) have 3.94 m diameter red jackets and 4.54 m diameter blue motor bodies, compared with 2.42 m and 3.28 m on G1. Each line has a 1.58 m diameter outlet. The [top view](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Plan.png) shows three independent bends entering the hall. Their horizontal runs stay below the windows. Four silos supply three main feeds and a shared additive header. The walkways, switchback and roof pipes reach 38.20 m on a 40 × 60 m slab.

The [six-sided glass hall](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Glazing.png) has the three visible levels of A3. The upper cyclones, intermediate dryers and ground-floor bagging line sit behind recessed glazing. The elevation hides the external equipment so all three levels are visible. The [drawing bath](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Drawing.png) carries fourteen strands through the surface and under the guides from the comb to the cutter.

## Checks

* Blender tested 63 equipment connections and checked the service lines and slurry routes for intersections. It traced all fourteen strands at the die, water and cutter. The glass check sampled 256 cells across the six faces, including the four angled sides.
* The [attachment study](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Attached-G2.blend) links both editable models by relative path. The [measurement file](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation-g2/Attached-G2.json) records all five flange rims for each of the four mounting positions.
* The video uses the staged GLB. The byte-identical installed model passed the same checks at the southwest socket of the G2 core via the normal game loader. The test checks packed finishes, transparent glass, five service markers, all thirteen rotating assemblies, idle jet visibility, pause and the eight-second cycle. The recording hides the host for close views. The first capture revealed a fan parenting error. The repaired model keeps the housings and ducts separate and checks rotating mesh bounds in Blender.
* The installed process attachment suite, all 18 orders on both core grades and the polymer heat recovery tests completed with zero failures. The source has 823,036 triangles including fine hardware. The staged GLB is 39.2 MB. Final imported LOD cost remains unmeasured.

## Rebuild and preview

```sh
blender -b -t 7 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_polymer_extrusion.py -- g2 build review attached
BAY=art_source/industrial_cores/large/polymer/extrusion-granulation-g2
REBIRTH_BUILDING_STAGE="$PWD/$BAY/stage" blender -b "$BAY/extrusion_granulation_g2.blend" --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --script tests/oil_bays_capture.gd -- extrusion-g2 check
AGENT_GODOT_WINDOW=1 godot --path . --script tests/oil_bays_capture.gd -- extrusion-g2
```
