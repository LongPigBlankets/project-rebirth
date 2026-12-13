# Ruined transformer variants

Intact G1/TL4 and G2/TL5 installed. Ruins are appearance candidates, not new grades, and remain staged for visual approval.

[Before/after review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transformers/ruins.html>)

| Ruined G1 · TL4 | Ruined G2 · TL5 |
|---|---|
| ![G1](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transformers/ruins-v5/renders/transformer_g1_ruined-iso.png>) | ![G2](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transformers/ruins-v5/renders/transformer_g2_ruined-iso.png>) |

Each is derived from the approved build-v4 editable source. Real tank apertures, exposed copper windings, missing roof panels, jagged broken bushings, stripped radiator sections, torn cables, frayed copper and slab-supported debris. The same foundation remains, with local scorch stains. Corrosion is packed into exportable albedo textures, not a Blender-only procedural shader.

Three LODs and 15 material surfaces per variant. G1 triangles: 37,261 / 17,257 / 12,313. G2: 65,037 / 30,537 / 19,421. All 310 Godot checks passed. Blender checks the 8×8 envelope, UVs and weathering attributes at every LOD. These checks do not prove exhaustive collision freedom.

No live electrical terminal markers are exported on the wrecks. They cannot claim a powered or working state. Repair interactions, map placement of pre-existing ruins and zone-unlock behaviour are not implemented.

`ruined-validation.json` records source/build/texture/artifact/render hashes, runtime results and five build attempts. Token counts are unavailable. No child agents or image API calls were used.

Insulator correction: surviving porcelain stacks now have cylindrical-UV soot/runoff textures, fine cracks and chipped rib sectors; the ceramic remains nonmetallic. Matching damage applies to both grades and all LODs. Intact installed buildings are unchanged.
