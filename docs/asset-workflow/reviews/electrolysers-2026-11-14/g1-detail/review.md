# G1 detailed rebuild review

Owner2026-11-14 requested G1 first, close to the detailed concept. Build authorised; installation remains unapproved. The prior G2/G3 renders were layout sketches, not the reference quality bar for this build.

Independent prebuild reviewer identified six timber/slate cells, brick piers, paving/drains, twin closed risers, hoist/chain hardware, copper buses/ceramic insulators and analog switchgear as essential. Gas spaces must remain divided with separate headers and returns; preserve ground access and inspect reverse side.

Proportions: prior text-only0.9m rims/7m tower exaggerated the tower relative to the raster. Latest owner request is interpreted as1.45m rims/5.4m actual tower inside the unchanged8×6m footprint and7m maximum. This is a documented visual interpretation for review, not an owner-approved dimensional change.

No additional paid imagery. Actual geometry, renders and checks pending.

## Final detailed draft — V4

Rebuilt six separately framed timber/slate cells,12sealed gas cover halves, electrode frames, brick piers, individually jointed paving and drains, copper busbars/ceramic insulators, three analog meter/switch bays, chain trolley/block/slings, dry electrode racks and twin braced closed process risers. Portable512px timber/slate/paving maps; shared weathered iron and brick. Editable source and3LODs preserved.

Independent reviewer /root/electrolyser_g1_review found and rechecked liquid routes traversing neighbouring cells, floating bus supports, unsupported headers and a narrow access aisle. Those were corrected; final minor bus guard post support corrected inV4. Gantry is a parked front-row manual handling pose, not a demonstrated rear-row service cycle.

V4: strict build/coverage/source checks pass;79,522/37,464/21,756triangles.23bounded actual-mesh/GLB checks pass, including6cells/12covers, liquid branches clear of neighbouring tanks, bus-terminal contact, grounded supports,0.9225m south aisle and4exported markers. Godot import passes;177candidate and36contract checks pass. Legibility fails terrain contrast0.02 against0.10. No threshold changed or exception requested; not ready for installation.

The first game preview mistakenly imported the new authoring folder’s.blend and reported texture import errors. Added the conventional art_source/electrolyser/.gdignore; final isolated import succeeds. No model installed into the live game.

Final independent V4 re-review:0critical,0major,0minor remaining in the bounded review; ready for owner appearance review. Terrain contrast remains an installation blocker.
