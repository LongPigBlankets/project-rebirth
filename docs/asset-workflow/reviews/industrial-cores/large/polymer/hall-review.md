# Polymer Works · main hall review

**Revise the loading approach, ridge and rear gable first.** The [rear render](../../../../../../art_source/industrial_cores/large/polymer/first/rear.png) exposes the blank end wall. The [strategy view](../../../../../../art_source/industrial_cores/large/polymer/first/strategy.png) reduces the roof monitor to a grey seam. The [front view](../../../../../../art_source/industrial_cores/large/polymer/first/front.png) hides the existing loading door behind process equipment. The [concept](concept.png) gets its scale from a raised glazed roof, warm brick panels and long window bands.

1. **Clear the route.** The 3.18 × 3.31 m shutter opens onto a pipe rack. A 10.37 m wide interior block starts just 0.69 m behind the wall. Shift equipment to the sides and leave a 5 m aisle. Consider a rear opening about 4.5 × 4.8 m aligned to an external road. Recess it 3–4 m for loading or shorten the hall, as only 1.46 m remains to the slab edge. Include horizontal shutter slats, a lintel, bollards, a pedestrian door and a separately marked walk. The apron alone cannot hold a full lorry.
2. **Open the roof.** Retain the 17.7° pitch, seams and eight vents. Replace the 1.15 m wide closed ridge detail with a 3.5–4 m wide, roughly 24 m long raised roof on aligned frames. Cut the underlying roof back, frame the ends and give both sides 1.2–1.5 m high recessed clear panes. The kit's `northlight` material is opaque. Reuse the actual openings and `clear` glass from the existing side windows. Tie the tall steel columns together with rafters and longitudinal bracing.
3. **Seal penetrations.** Each flat vent base spans 1.56 m across a slope that falls about 0.50 m over that width. Form tapered curbs and flashed uphill edges. Carry gutters to secured downpipes with drain shoes. Support the hall feed line from the cross rack through a solid wall panel.
4. **Give the gable scale.** Break up its 21.61 × 13.27 m rectangle with three upper glazed bays, brick piers, lower brick infill and recessed frames. Keep smaller fields of light corrugated sheet, muted sea green roofing and restrained weathering below vents, sills and eaves.

Dimensions come from the reviewed [hall helper](../../../../../../tools/blender/industrial_cores/works.py) and [Polymer Works layout](../../../../../../tools/blender/industrial_cores/large/plant_polymer.py). The changes above are recommendations for the next build. Check the rear approach and monitor in the same two camera views after rebuilding.

## Changes after review

The north shutter now opens onto a clear aisle over 5 m wide, with a separate walking route and a 4.725 m apron. A lorry needs the connecting road for manoeuvring. Eight ventilators sit on flashed curbs. Recessed glass runs along the raised ridge, walls and both ends. The saved scene passed the ray tests through all 672 panes.

[Compare the two models](pass.html#hall)

## Rear loading revision

The [new dock](pass.html#dock) replaces the single at-grade entrance. Individual pallet lifts feed two loading platforms, each under a hoist. The staff entrance has a separate railed walkway. The two roof levels share a 3.44 m rise over 10.805 m of horizontal run. All 672 recessed panes remain in place.

| Output | X | Y | Z | Interface |
|---|---:|---:|---:|---|
| Pickup | −11.785 | 57.838 | 0.944 | Bed 0.835 m above paving |
| Lorry | −4.965 | 57.838 | 1.601 | Bed 1.492 m above paving |
| Conveyor | −1 | 60 | 0.80 | Bulk goods on the belt surface |
| Pipe | 5 | 60 | 0.65 | Liquid at the flange centre |

All coordinates are metres from the core origin in Blender. The bay points lie on the rubber buffers at bed level. Outputs face +Y. The scene stores these markers under `dispatch`, separately from the four side stations. The project’s granulator and mixer supply the reference heights for the bulk and liquid connections.

The [vehicle preview](pass.html#loading) checks the near-detail vehicle meshes against dock fittings at rest. An approach road outside the footprint is still needed. The installed G1 stages plastics outside the rear bays for vehicle collection. Keep the approach clear. The belt and liquid connections have port markers and no automatic routing.
