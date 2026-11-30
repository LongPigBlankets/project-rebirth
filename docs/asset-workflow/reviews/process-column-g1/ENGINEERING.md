# Process Column G1 — TL2–3

## Owner geometry and shared contract

This review implements the owner's 8 m cylinder, 10 m G1 with two module slots, and identical generic cylindrical exteriors. On 2 October the owner rejected the shallow cap and requested a clearly rounded dome, allowing 3–4 m rise. The revised spherical head rises 3.5 m; flange and vent make the total additional height 3.75 m, giving 13.75 m filled height. The planned ladder keeps the lower sockets fixed: 15 m / three slots and 20 m / four slots below their caps (18.75 m and 23.75 m including caps). Only G1 is built here.

| Element | Vertical interval |
|---|---:|
| Permanent enclosed bottom section, including foundation | 0–1 m |
| Module slot 1 | 1–5 m |
| Intermediary pipe and support bay | 5–6 m |
| Module slot 2 | 6–10 m |
| Removable dome and short vent, filled only | 10–13.75 m |

The 4 m module height follows from the specified totals: `1 + 4N + (N - 1) = 5N`. The existing frame and rails stay within 10 m; only the removable dome assembly occupies 10–13.75 m. Its spherical shell rises 3.5 m above the flange, with a short open neck and supported weather hood within the total 3.75 m allowance. The cylinder shell diameter is 8 m; flanges reach 8.2 m. A proposed **12 × 12 m reserved floor** accommodates the external frame, galleries and stairs. This floor size is an author layout proposal, not an additional owner-specified dimension.

The empty GLB contains the full frame, foundation, permanent base, access, intermediary plumbing, receiver tank and lower pipe rack. The receiver inlet is temporarily blanked. The filled GLB adds two copies of the same generic module and the chassis-owned dome with its overhead/downpipe and upper supports, and removes the temporary pipe blanks. Both exports use identical chassis meshes. Floors and frames belong to the column grade; fitting a different process section will not change their materials.

## Construction and appearance

- Shared brick paving/foundation; no new brick texture, no concrete slab.
- Riveted dark forged-iron frame, with built-up I sections, anchor plates and offset crossed braces.
- Grey coated cylinder skin, small chemistry-green bands, steel service pipes and brass manual gauge. No electronic instrumentation or high-tech alloy palette is implied at TL2.
- Full 8 m shells with smooth cylindrical walls, flat end diaphragms and modest seams. These are generic visual envelopes, not scaled-down copies of complete standalone machines. A separate smooth spherical head covers the upper diaphragm; its small weather vent serves this outer enclosure, not a newly defined gameplay port.
- Two circular galleries, an external switchback stair and lower entry steps. A framed opening in the north girder clears the final stair treads. Braces above the circular galleries retain 2 m of headroom.
- The 1 m intermediary bay contains one central and three peripheral transfer spools, support arms, a peripheral band and tie rods. Their bores align with the module end diaphragms. Empty-state pipe blanks and top closure plates remain mechanically supported.
- East risers pass through cut floor openings. Their external ends are capped review plumbing. This candidate does not declare usable recipe ports.

The model is an engineering-informed visual layout; no pressure-vessel or structural rating is asserted. The transfer bay is visible in the dedicated view and in the empty variant; the upper gallery partly conceals it from an elevated isometric camera.

## Dome receiver addition — owner request, 2 October

A 320 mm outside-diameter hollow pipe leaves a bored, reinforced nozzle high on the dome. Curved elbows route it outboard to the east, then down to a small receiver at X=5.35, Z=2.4 m beside the existing service bank. The receiver is 1.1 m in diameter on four short legs, with a rounded head, low liquid drain and high gas takeoff. Its outlet stubs are capped like the existing bank; the previous stubs retain their positions.

The pipe is supported by an upper saddle and a rack tied to the frame, with clamps along the descending run. Both the tank and vertical pipe stay outside the circular galleries. The overall 12×12 m floor and 13.75 m filled-height envelope remain unchanged. The empty preset keeps the receiver, its inlet blank, and the lower rack; the dome, delivery pipe and upper supports are removed together. The upper rack reconnects at the original 10 m frame level.

This is receiver geometry, not an added condenser or a claim of automatic condensation. The visual gas/liquid takeoffs do not introduce new functioning recipe ports in this pass. Targeted triangle-surface intersection checks cover the delivery pipe against the original frame and access meshes, in addition to the existing bounds, mounting and stair checks.

## Mounting, upgrades and scope

The new interface is `column/process-section-v2-8m`. Sockets start at Y=1 and Y=6, with local clearance ±4.12 m horizontally and 0–4 m vertically. The package includes an independently exported, local-origin generic section. The runtime test mounts two copies into the empty host using the real `module_assembly.gd` API and tests both occupied and incompatible sockets.

Earlier approved fractionating sections use the smaller v1 contract. They are deliberately rejected here rather than scaled automatically. A future working section needs purpose-built internal geometry and services within the new envelope. Capacity, hydraulic behaviour and recipe connections need separate decisions. The plain wrapper does not establish those facts.

The old batch column JSON is archived in `original-brief.json`. `scoped-contract.json` and `section-contract.json` are authoritative for this review. The design rules and building design document point to this revision. Game placement, grade migration, recipes and fluid simulation are not changed by this asset pass.

## Verification

Blender checks all LODs for floor/height envelope, slot height, UV and weathering attributes, stair radial clearance, gallery brace headroom and tread/frame overlap. These targeted checks do not certify every possible mesh intersection. Intended flange joints and bolted structure have contact.

Godot checks imported geometry, identical chassis meshes (including comparison against the pre-dome v5 empty host), dome presence/absence, fixed/rotated socket transforms, section clearances, real mounting, occupied-socket rejection, v1 incompatibility and the one-metre inter-slot gap. Filled, empty, reverse, dome detail, receiver detail, full pipe route, stairs, intermediary, top and LOD views are captured. The assembled section view tests the reusable parts, separately from the preset filled export.

Runtime cost is measured in the isolated Compatibility review scene. Frame times include vsync and are not isolated GPU timings. No animation is required for this static chassis. No new textures or paid image calls were made. Review is by the parent author, not an independent reviewer; usage telemetry unavailable to the author is recorded as null.

## One-slot variants — 2 October

The owner approved the v10 two-slot and empty appearances; their exact hashes are recorded in `approval.json`, with the original manifest archived. Those two GLBs are byte-for-byte unchanged in v12. Their Blender images therefore reuse the approved v10 renders, at the same camera scale. Godot recaptures all four configurations together.

- **Lower slot only:** process cylinder at Y=1–5 m; upper slot at Y=6–10 m replaced by bypass pipes.
- **Upper slot only:** process cylinder at Y=6–10 m; lower slot at Y=1–5 m replaced by bypass pipes.

Both retain the permanent filled 1 m bottom section, full frame, floors, stairs, intermediary bay, dome and receiver. No full cylinder is hidden inside the bypass bay. The bundle has a 1.2 m outside-diameter central trunk and three 0.32 m outside-diameter return lines. The smaller lines narrow towards a 1.15 m centre radius through the bay and fan back out to the existing 2.6 m-radius connections at its ends. Flanges and crossbar clamps provide readable joints and support.

The two bypasses are copies of the same 4 m piece. A local-origin `process_column_bypass_v2.glb` and scoped contract are supplied for reuse. This is a non-processing slot insert, not a second process module or an extra capacity source. Runtime tests assemble each configuration from an empty chassis, one independent process-section GLB and one independent bypass GLB, using the real mounting API. They check occupied/removed groups, common chassis, bounds and mounting datums. Process hydraulics remain outside this visual pass.
