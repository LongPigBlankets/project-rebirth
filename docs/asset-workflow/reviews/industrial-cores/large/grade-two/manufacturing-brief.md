# Manufacturing Core G2 · TL6 installed

## Blender review

[Model](../../../../../../art_source/industrial_cores/large/manufacturing_g2/manufacturing_g2.blend) · [Front](../../../../../../art_source/industrial_cores/large/manufacturing_g2/front.png) · [Working cycle](../../../../../../art_source/industrial_cores/large/manufacturing_g2/working.mp4) · [Measurements](../../../../../../art_source/industrial_cores/large/manufacturing_g2/checks.json)

The approved concept shows more space beside the tower than the game plot allows. The model carries the side walls out to the existing 40 m boundary, keeps all four couplings and leaves the crane under the two overhead belts. The tower is 43.29 m high including services. The [rear view](../../../../../../art_source/industrial_cores/large/manufacturing_g2/rear_bays.png) shows slimmer frames on the tower and [flush glazing on floors three to five](../../../../../../art_source/industrial_cores/large/manufacturing_g2/rear_glass.png). The lower mullion faces narrow from 115 mm to 56 mm. The upper panels use clear glass fins, 14 mm joints and small steel fixings. The corner posts and floor edges remain blue. The control centre contains two server floors and a control room under the communications mast.

The south yard has a pair of four-column presses, two machining centres with moving cutters and two wire-fed additive cells. Each printer traces the rim of a ribbed casing. Seven floor robots work on motors. The press and lathe close-ups clear foreground equipment for inspection. The overview shows the complete model.

### Rear dispatch

Facing the [rear of the plant](../../../../../../art_source/industrial_cores/large/manufacturing_g2/rear_bays.png), the left side has two vehicle berths under one canopy. The lorry platform stands 1.492 m above the apron and the pickup platform stands 0.835 m above it. Both include a leveller, a pallet lift, a chain hoist and separate steps. The [vehicle clearance study](../../../../../../art_source/industrial_cores/large/manufacturing_g2/loading.png) uses the existing game meshes. Vehicles and the approach road appear only in that render.

On the right, [four conveyors](../../../../../../art_source/industrial_cores/large/manufacturing_g2/dispatch.png) meet the plot boundary at X −5, −9, −13 and −17 m, Y +60 m and Z 0.8 m. Each has a separate marker, motor, light and wall opening. A guarded staff entrance splits the two dispatch areas. In [Godot](../../../../../../art_source/industrial_cores/large/manufacturing_g2/godot-dock.png), select Rear Dispatch on the core or an attachment to route both its jobs. Automatic distributes batches across connected conveyors, defaulting to settlement stock if none are connected. A numbered outlet delivers to the clear tile at the end of its run. Select a vehicle bay to stage the finished batch for a loading order.

### Animation

Play frames 1–480 at 24 fps in Blender. The key at frame 481 matches frame 1. The assembly tower has two guided platforms with ten independently posed arms. Each arm reaches the pin on a stationary load, then folds out of the travel path. Each of the front receiving platforms has a 16.38 m stroke. Fixtures, stock and partially printed parts represent a repeating process. They do not accumulate across loops.

The [installed G2 model](../../../../../../art_source/industrial_cores/large/manufacturing_g2/godot.png) uses a 20-second production loop for the [tower](../../../../../../art_source/industrial_cores/large/manufacturing_g2/godot-tower.png) and yard. The front lifts share a 25.2-second cycle with their incoming trays. Both pause in place when work stops.

### Verification

The saved file passed ray tests on 1,145 panes, both infeed routes and four transfer slots. The animation checks sample lift positions and tool alignment at each frame, test arm intersections with the load and cables every other frame and compare start and end transforms for all 65 animated objects.

Rebuild with `blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/plant_manufacturing_g2.py`. Set `MFG_VIEWS="front rear_bays rear_glass shaft line lathe press printer floor strategy control rear dispatch loading"` to regenerate the review set. Run `manufacturing_g2_checks.py` against the saved file. Run `manufacturing_g2_preview.py` on the same file to write the preview frames.

## Original design brief

Keep the 40 × 120 m plot and the flow from the south lifts to the north dispatch hall. The two transfer openings on each long wall stay at ±30 m along the building, with the belts 1.52 m above grade. G2 must still mate with all six existing manufacturing attachments. The game retains the wider Power Electrics opening wherever that attachment is fitted.

The [142 core orders](../manufacturing/recipe-bonuses.html) range from formed stock to complete machines. The proposed upgrade uses visibly separate machining and motor assembly lines under an open frame. The enclosed precision hall has a control mezzanine and automated storage. The revised glass tower replaces the original 30 m hall.

## Vertical assembly revision

[Current mockup](manufacturing-vertical.png) and [earlier study](manufacturing.png)

Replace the pitched hall with two flat-roofed glass buildings. On the right, five assembly levels surround a transparent shaft. The two lifts carry large gearboxes and drive assemblies to robot arms at different heights. Provide independent guideways, positive workholding and full clearance with the grippers parked. On the left, a glass cube houses the control centre and servers. The rooftop mast, dishes and communications cabinets should remain legible at map scale. Keep the side walls and transfer slots at the original plot boundaries even though the concept widens at the rear.

## First study references

1. [G1 front](../../../../../../art_source/industrial_cores/large/manufacturing/front.png)
2. [G1 overhead](../../../../../../art_source/industrial_cores/large/manufacturing/strategy.png)

## Prompt

Generate one beautifully finished Blender-style isometric 3D game asset concept for Project Rebirth, the TL6 Manufacturing Core G2. The two reference images are the SAME current older Grade 1 factory from two angles. Design its upgraded, very advanced high-throughput automated precision engineering works. Keep the distinctive silhouette and equipment flow but make the architecture, colour and automation visibly a generation beyond the reference. Modern contemporary industrial engineering, grounded, legible. Single wide landscape 3:2 image. Three-quarter orthographic studio view looking down from front right at about 30 degrees elevation, halfway between these two views. Open front lower left, long right side visible, rear upper right. Exactly one entire isolated long 40 by 120 metre factory with margins on a warm light grey plain background, tight ambient contact shadows, soft bright skylight, crisp metal highlights. No people, text, lettering, graphics or vehicles.

The front two thirds of the works is an OPEN steel frame nave as in the reference. No roof sheets at all on this portion, just airy spaced pitched silver steel trusses spanning from side wall to side wall above the machines and high flat-topped side walls. Keep the short south end fully open so the machinery is clearly visible. At the open end two adjacent industrial cargo lift towers with pallets and sturdy yellow safety cages rise from twin receiving conveyors on the ground. Exactly TWO PARALLEL supported elevated dark conveyor belts emerge at the lift heads and travel straight down the entire central spine just below the trusses into two real openings high on the taller rear building. Below them a yellow overhead bridge crane on tracks spans the width. On either side of the central aisle demonstrate fully automated precision manufacturing in ample detail: an orderly row of large pearl white and blue enclosed CNC lathes with dark sliding windows and machined silver shafts, ranks of orange 6-axis robotic manipulators tending large blue industrial motors on fixtures opposite, clean safety fencing and yellow painted walkways. Leave room to read each machine.

The rear third is a taller enclosed multi-level precision assembly and test hall about 30 metres tall, black-framed clear corner curtain glazing revealing machinery, an illuminated control mezzanine and automated parts racks. Two pitched standing seam roofs with long raised matching glazed ridges, gutters and compact grouped rooftop air handling equipment. Give the building handsome clean pearl-silver insulated ribbed wall panels, a bold continuous deep cobalt blue fascia and blue structural uprights, long horizontal bands of recessed transparent blue-grey glass at two levels, with a dark concrete plinth instead of old brick. Two separated low rectangular yellow-edged roller transfer portals cut directly into the visible long side at one quarter and three quarter length for future attachments. Everything fits flush on one long narrow rectangular base, no attachments. A highly detailed, art-directed modern industrial miniature with believable scale, bright and readable interiors, richly textured and meticulously modelled in the style of the reference. No surrounding scenery or sci-fi glow.

## First study review

The [TL6 mockup](manufacturing.png) keeps the double lift and divides machining from motor assembly. It places the forward crane close to the lift heads. In Blender, separate the crane rails vertically from the conveyor supports and keep both lift shafts clear of the bridge travel. Use full-span trusses above both belts. Match the side ports to G1 before testing the six attachment types.
