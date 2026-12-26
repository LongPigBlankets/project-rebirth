# G2 metal refinery · glazed roof and electric arc furnaces

Revise [the original G2 study](metal.png) within the [same site and port brief](brief.md). Keep the existing game’s twin arc furnace precedent in art_source/furnace/furnace_g3.blend. Use the three-electrode AC arrangement described by the [Heat Treat Consortium](https://heattreatconsortium.com/metals-advisor/electric-arc-furnace/electric-arc-furnace-equipment/). Single owner-requested ImageGen concept revision.

Edit this existing G2 Metal Refinery game asset mockup for Project Rebirth. Same detailed polished Blender isometric rendering, soft daylight neutral beige backdrop, matching scale. Keep the entire long 40 x 120 m unit visible including all corners with 5 percent breathing room around the complete model. Keep the three bright yellow bridge cranes, long copper cells and front balcony control booth at lower left, rear silver silos and stacks at upper right, dark steel frame, long side pipe and attachment docks. Make BOTH major changes below very clear.

1. Demolish the whole repeated sawtooth roof and replace it with ONE smooth broad, completely FLAT HORIZONTAL GLASS roof on the tall main hall, translucent grey blue architectural glass rectangles on a fine regular dark structural grid with a few white reflections and some trusses visible underneath. ONE exception at its left outer edge only: a wide sloping glazed CHAMFER along the full length of the far LEFT long wall, angled 45 degrees like the upper-left corner of a rectangle cut off. As seen on the near tall short gable face behind the balcony, the outline goes vertically up on the left then diagonally up-right over a single bevel, then a long perfectly HORIZONTAL flat top across 80% of the building width to a square right corner, then vertically down. One uninterrupted glass plane across the top, one slanted strip on the left. Make that beveled left edge conspicuous in the silhouette. Absolutely NO ridges, peaks, zigzags, valleys, roof steps or separate pitched roofs. Preserve perspective. Show a little more of the roof from above if necessary.

2. Replace both open glowing crucibles, yellow hanging hooks and pyramid hoods on the viewer-facing long side with TWO LARGE visibly engineered 3-phase AC electric arc furnaces (EAFs). Make these the signature feature next to the glass roof. Each is a large squat circular grey ribbed furnace shell on a supported tilting cradle with CLOSED round steel water-cooled lid, bright copper power feeds, hoses and chunky rear hydraulic lift masts. Exactly three prominent, tall, black graphite electrode rods per furnace arranged in a close triangle go vertically THROUGH its lid, with their upper ends gripped by three horizontal copper electrode arms connected back to the lift columns by heavy looping black power cables. Clearly expose the vertical rods, no canopy hiding them. Short side outlet elbow at the back of each furnace lid connects to the existing elevated silver exhaust header and filter plant. Warm orange glow at small lower tapping mouths and molten metal in a narrow lined channel towards front and nearby docking point. No exposed open pot tops. Enlarge the furnace area for legibility, working machinery visibly in front of the long side wall. Preserve everything else. No letters, labels or graphics.

## Blender review

[Model and views](index.html#metals) · [Editable scene](../../../../../../art_source/industrial_cores/large/metals_g2/metals_g2.blend)

The G2 study uses the existing cell banks and four G1 docking faces. Three bridge cranes share the original runway. The front 32 m of the 34 m hall has 160 horizontal roof panes and 80 along the west bevel. The rear 25.6 m carries the pipes, cooling fans, transformers and switchgear on solid metal roofing. Two openings in the rear west wall reveal mixing tanks and solution receivers. The highest cable loop reaches 39.76 m. The furnace shells measure 9.28 m across the upper jackets. Each has a dedicated set of graphite electrodes and a separate exhaust elbow. Both feed the same three-filter train.

The angled view hides part of the trough behind the service rack. The overhead and tapping views show how the melt travels past the crane runway to the southeast station. The stacks sit slightly farther forward than in the reference to keep each stack beside its filter. The glass reveals the roof structure and suspended lighting rails.

Rebuild and verify from the project root.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- metals_g2
blender -b -t 4 --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py -- metals_g2 metals
```

The checks measure the saved meshes in their displayed positions. Furnace tilt and electrode travel are not animated. G2 now uses its own game model. During production the four cooler fans turn and the crane raises the spreader before traversing between the lorry and pickup lanes.

## Rear dispatch revision

[Compare the loading arrangements](index.html#dispatch). The outer two silos remain. A travelling bridge now spans the two middle positions. Its hoist uses the front crane's twin drums, with a separate lower block and a paired sling for a strapped ingot bundle. A roller conveyor feeds it from the hall. The trolley starts above the lorry lane. The saved source excludes the two inspection vehicles.

| Vehicle | Stop centre X, Y (m) | Deck above apron | Hook centre X, Y (m) |
| --- | --- | --- | --- |
| Pickup | −3.84, 53.11 | 0.835 m | −3.84, 54.40 |
| Lorry | 3.84, 47.84 | 1.492 m | 3.84, 54.40 |

The lorry cab needs 3.92 m of straight approach beyond the north boundary while loading. Keep this approach free when placing the site. The geometry check covers both parked vehicle meshes and the suspended bundle at four lowering positions. These are static fit checks. Traffic routing, crane scheduling and inventory transfer remain outside this Blender study.

For the Blender inspection pose, move `Dispatch / spreader` in X between 0 m over the lorry and −7.68 m over the pickup. Lower it on Z from 0 m by up to 2.992 m for the lorry or 3.649 m for the pickup. Return to the raised position before moving across the lanes. The trolley follows X and the drum cables extend with Z. Add `dispatch` after `metals_g2` in the build command to render just the rear, gantry and two vehicle studies.
