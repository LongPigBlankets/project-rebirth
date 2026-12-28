# Extrusion & Granulation · TL4 Blender review

The [approved B2 concept](b2.png) is the reference for the [model](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/extrusion_granulation.blend) and [overall view](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Overview.png). The slab measures 40 × 60 m. The highest pipe fitting reaches 29.99 m. This is a Blender source model and two linked placement studies. Game installation and LOD exports are separate.

## Flow through the plant

The four striped silos feed two dosing units on the tower. Each unit delivers material to its own screw inlet. The [two extruders](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Lines.png) have separate underwater cutters. B2 showed a short loop above one cutter. Both lines now rise independently through the opaque strip in the [glazed hall](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Glazing.png) and enter separate dryers. A high pipe carries the dry pellets to the classifier above the packing rollers.

The low drain from each dryer joins the line feeding the [open pool](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Basin.png). The return jet disturbs the water near the far wall. A submerged intake supplies the filters, plate exchanger and pumps. A tee splits the cooling supply between the cutters. The roof gutters discharge separately. The ripples and foam are modelled in place. The pump and screw couplings have a four-second motion preview.

## [Fibre drawing bath](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Drawing.png)

The pool now spans 17.84 × 11.44 m, up from 13.84 × 11.44 m. It extends towards the core without moving the return jet, filter intake or transfer station. Fourteen white strands emerge through a comb of nozzles in the solid end wall, pass beneath two partially submerged guide rollers and rise into the cutter at the opposite end. The strand centres run about 26 cm below the mean water surface between the two guides. The fibres are thickened for readability at game scale.

The four rolls turn in the Blender preview. The take-up roll runs twice as fast as the feed roll. The two guides turn in the opposite direction because the strands pass underneath them. The strands follow a fixed path. This is visual equipment only and adds no recipe or resource.

## Placement

The [tower and roof detail](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Clearance.png) shows the four silos and their frame shifted 2 m towards the south edge of the attachment. The nearest steelwork clears the roof by 1.20 m and the tanks clear it by 3.03 m along the length of the slab. The outer stairs remain 1.09 m inside the boundary. Both dosing pipes bend back to their original extruder inlets. The build checks these separations against mesh vertices and checks the four inlet pipe centres.

- [G1 plant](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Plant.png) · [Courtyard](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Courtyard.png) · [G1 Blender scene](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Attached-G1.blend)
- [G2 plant](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Attached-G2.png) · [G2 Blender scene](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Attached-G2.blend)
- [Five couplings](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Joint.png) viewed in section from above, with the camera clipping through both canopies and vertical elbows to expose the horizontal joints.

The views use the southwest bay. The build checks the 24 rim vertices on each of five pipe ends against each of four bays on both plant grades. The maximum mismatch was 0.003815 mm. The [G1](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Attached-G1.json) and [G2](../../../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Attached-G2.json) measurements are in millimetres. The source also checks 34 internal mesh contacts, including contact of every strand with the die, water and cutter, and 72 inset wall panes. These tests cover geometric fit in Blender. They do not simulate fluid flow.

## Rebuild

Run from the repository root. Keep the two plant sources in place so Blender can resolve the relative links.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_polymer_extrusion.py -- build review attached
```

## Installed in Godot

Extrusion & Granulation is a TL4 attachment on either grade of Polymer Works. Its two slots can run all 18 Polymer Works orders. The five thermoplastic routes, including both G3 recipes, run at 1.5× speed. Output goes to the core docks. The construction bill, crew size and construction time follow Solvent Recovery provisionally.

[Installed G1](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g1-installed.png) · [Installed G2](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g2-installed.png) · [Fibre bath in Godot](../../../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g1-drawing.png)

Export after rebuilding the source. The process attachment tests check ports, the two jobs, motion, glass, the pool and dock delivery.

```sh
blender -b art_source/industrial_cores/large/polymer/extrusion-granulation/extrusion_granulation.blend -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --import
godot --headless --script tests/oil_bays_test.gd
```
