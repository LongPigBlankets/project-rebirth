# Process Column G3 · TL5

G3 completes the owner-defined column ladder: four generic 8 m diameter cylindrical sections, a 20 m chassis and 23.75 m overall height including the rounded dome and vent. The proposed reserved floor remains 12 × 12 m. Slot bottoms are 1, 6, 11 and 16 m; each slot is 4 m tall. Three 1 m intermediary bays occupy 5–6, 10–11 and 15–16 m. The enclosed bottom stays present in both filled and empty variants.

## Grade construction and appearance

The shared graded builder derives both G2 and G3 from the approved G1 editable source. It adds complete bays instead of stretching the process cylinders. G3 replaces the square frame with six posts on a regular hexagon of 5.7 m circumradius. Hexagonal girders and five braced faces support the unchanged circular sections. Six radial spokes carry each bearing ring to the hexagonal face girders, avoiding the service risers. Six switchback stair flights and intermediate landings reach all four galleries; G3 flights use a 3.6 m run for each 2.5 m rise (15 treads), with 0.9 m end landings between the rear frame posts. Structural openings clear the stair treads. Landing supports extend from the foundation.

Each G3 wrapper now has a 2 m green lower half across its full 4 m module height; G2 retains its 1.2 m bands. The green and grey/stainless courses share their boundary and wall radii, rather than using overlapping paint skins. Rebuilding these surfaces creates native UVs and uniform weathering without distorting the texture. Unchanged components retain their existing surface attributes.

G3 uses the established Shared Stainless finish for the upper cylinder skins and dome, satin steel on the frame and braces, clean chemistry-green paint on bands and girder flanges, and the shared Fine Concrete pad. The first trial used satin cylinder skins, but their runtime appearance was too dark; bright stainless gives the cladding a clearer material distinction. No new finish tokens or textures are introduced.

A small supported control cabinet sits outside the front corner. Its legs reach the pad, the conduit turns around the structural post, and small teal status units have short brackets at the gallery levels. These are restrained instrumentation cues, not working control logic or animated sensors. The process sections themselves retain the plain cylinder silhouette requested by the owner.

The dome and its pipe/rack move up with the top structure. The receiver tank, both ground outlets and all four G2 service-bank ends keep their existing positions. The upper service riser remains connected to the same third-tier visual termination; internal transfer spools continue through the new fourth tier. No new external stub is invented for the fourth stage. The empty variant removes the dome and overhead line, retains the receiver and permanent plumbing, and displays capped transfer stubs.

## Mounting and scope

The socket interface remains `column/process-section-v2-8m`, with ±4.12 m horizontal and 0–4 m vertical clearance. Lower G1 and G2 socket transforms are preserved exactly. A separately exported G3 skin variant uses the same interface and is mounted four times in the runtime review. It changes visual finish, not section scale or recipe semantics. The old small v1 interface is rejected.

This package contains filled and empty appearance candidates, editable Blender source, three LODs per GLB and a standalone generic section. It does not install a playable column, define process internals or live fluid connections, implement grade migration, or establish a pressure/structural rating. Mixed-occupancy presets are outside this pass. The scoped JSON supersedes the archived original brief's small dimensions and attached process machinery.

## Checks and provenance

Blender checks all LODs against the floor and height envelope, module slot heights, UV/weathering presence and uniform weathering on changed surfaces. Targeted checks cover stair/girder contact, overhead pipe/frame/access intersections and the added service-riser/frame/access/module clearance. G3 also checks new bearing/crown spokes against the fixed service risers and stair treads against the hexagonal frame. Intended joints retain contact; this is not an exhaustive collision proof.

Godot checks imported geometry, identical chassis in filled/empty states, socket transforms in four rotations, occupied/incompatible socket rejection and actual mounting of four independent sections. The ladder row uses one camera scale for approved G1, revised G2, filled G3 and empty G3. Reverse, stairs, pipe bay, receiver, dome, top, assembled and LOD views are available. Blender renders provide a second visual check of the exports.

The manifest records source, contracts, texture and tool executable hashes alongside artifact/render hashes. Runtime draw-call deltas and scene frame times are reported; frame times include scene overhead and are not isolated GPU measurements. Usage telemetry is null where unavailable. The parent author built and reviewed the assets, without subagents or paid image calls.

The removable dome has a 0.28 m tall black forged-iron base ridge with beveled edges. Its inner profile follows the spherical head and seats on the existing flange; flange bolts are raised onto the new rim. This uses the shared Forged Iron finish, with uniform weathering. The collar stays with the removable dome, preserving the empty chassis and height envelope.

The G3 hexagonal frame stays within the existing 12 × 12 m pad. Three north girders recess into the intermediary bays to clear the upper stair flights. Receiver-rack and service-bank brackets extend to the new frame; the instruments move onto the southwest hexagonal post. Module sockets, skin geometry and external service endpoints are unchanged.
