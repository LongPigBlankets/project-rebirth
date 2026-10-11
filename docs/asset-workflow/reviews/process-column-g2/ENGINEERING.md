# Process Column G2 · TL4

G2 extends the approved G1 by one 5 m tier: the same 8 m generic process cylinder, a 15 m frame and 18.75 m total height including the rounded dome and vent. The proposed floor remains 12 × 12 m. G1's two-module, empty and one-module variants are approved separately; this package proposes the filled and empty G2 appearances.

| Element | Height interval |
|---|---:|
| Permanent enclosed bottom and foundation | 0–1 m |
| Slot 1 | 1–5 m |
| First intermediary bay | 5–6 m |
| Slot 2 | 6–10 m |
| Second intermediary bay | 10–11 m |
| Slot 3 | 11–15 m |
| Rounded dome, flange and vent | 15–18.75 m |

## Grade-owned construction

The G1 source is copied into new editable collections; its approved files are untouched. Full-height columns, cross-bracing, built-up girders and bolt plates support the extra tier. A second pair of stair flights extends the switchback stair to the third gallery. The former top landing becomes an extended intermediate landing connecting both storeys. Landing columns start on the foundation; their tops extend to the new platforms rather than duplicating floating supports. Both north girders have framed stair openings.

The floor uses the shared Fine Concrete texture with the established 0.24 UV scale. Structural members use coated grey steel and clean chemistry-green girder flanges; braces and galleries use satin steel. Owner revision, 4 October: each module has a 1.2m clean green band instead of the original 0.4m band. The two contiguous cylindrical skin courses are rebuilt at the same radius with native UVs, avoiding overlapping paint overlays. The remaining grey skin uses the shared coated finish. Uniform weathering applies only to rebuilt skins and replaced chassis finishes. No new textures or material tokens are introduced. The explicit process-column allowlist includes the reused finish families.

The new tier repeats the 1 m transfer bay, with central and peripheral spools and support rings. The dome and overhead receiver pipe move up 5 m; the receiver tank and liquid/gas stubs retain their ground positions. The support rack is extended and tied to the frame. The empty preset removes the dome and its overhead line, keeps the permanent bottom and both pipe bays, and uses temporary transfer and receiver blanks.

A fourth capped service riser feeds the upper bay. Its ground end is at (5.45, 0.46, -1.6) m, with a vertical leg at X=4.15 m. That route clears the perimeter girders and process cylinders. The first two gallery floors and their intersecting tread ribs have clearance holes. An angled upper bracket reaches down from the 10.8 m girder to the pipe before its top elbow. The three pre-existing service stubs and both receiver outlets remain in their original locations.

## Reusable section and limits

The three sockets use `column/process-section-v2-8m`, at Y=1, 6 and 11 m. A section is 4 m tall, with clearance ±4.12 m horizontally. The generic section GLB is regenerated from the first module at local origin so separately assembled sections carry the same taller bands as the filled preset. The interface and envelope remain unchanged. Runtime verification loads three separate section assets and mounts them into the empty chassis through `module_assembly.gd`; it also rejects an occupied socket and the old small-diameter v1 interface. The first two socket transforms match G1 exactly, including under host rotation.

This is an appearance and modular-geometry review. No pressure rating, capacity, process internals, live recipe ports, hydraulics, game placement or upgrade migration is implied. The existing small process modules require purpose-built v2 internals. G2 mixed occupancy presets and G3 are outside this pass. The JSON scoped contract supersedes the archived old batch dimensions for this asset.

## Verification and provenance

All three LODs are checked for the overall envelope, module height, UV and weathering attributes, and clean weathering on replaced finishes. Targeted geometry checks cover stair treads against girders, the overhead receiver line against frame/access, and the new service riser against frame/access/module surfaces. Intended structural/flange contacts remain. These checks are not an exhaustive collision or structural certification.

Godot verifies imported vertex bounds, identical shared chassis geometry in filled/empty exports, lower socket compatibility, all three real module mounts and the one-metre separation. Isometric, reverse, stairs, pipe-bay, receiver, top and LOD captures are provided. Blender isometric captures independently check the exported GLBs. G1 and G2 use the same camera for the comparison row.

The manifest includes source, tool executable, shared texture, contract, output and render hashes. Runtime draw calls and scene frame times are measured in an isolated Compatibility scene; frame times are not isolated GPU timings. Usage counters unavailable to the author are null, not zero. No child agents or paid image-generation calls were used. The author performed the visual review; there was no independent reviewer.
