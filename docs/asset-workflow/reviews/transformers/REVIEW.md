# Transformer G1–G2 review

Status: intact G1/TL4 and G2/TL5 approved and installed as placeable power-factory prototypes from build-v4. Ruined appearance variants are staged separately for review.

Two 8×8 m transformer candidates. Shared plot, service side and connection anchors; G2 needs a 400 kV supply and is not a transparent replacement for the 100 kV input of G1.

| G1 · TL4 · 100→400 kV | G2 · TL5 · 400→800 kV |
|---|---|
| ![G1](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transformers/build-v4/renders/transformer_g1-iso.png>) | ![G2](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transformers/build-v4/renders/transformer_g2-iso.png>) |

[Side-by-side review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/transformers/index.html>)

The equipment uses shared concrete, enamel, sheet grey, satin steel, polished metal, dark alloy and porcelain, with burgundy power-category accents. The 8×8 m plot is a compressed game representation; no real high-voltage safety clearance is implied.

Validation: 268 Godot checks and 3,244 selected source-geometry checks pass. Verified three LODs, UVs, opaque PBR surfaces, rotated network anchors, bounded footprint, rail/bearer contacts, separated bushings and cabinet access. Studio front/rear and Godot previews were inspected. This is not exhaustive collision or swept-motion validation. G2 fans are at rest.

| Grade | Near triangles | Medium | Far | Surfaces per LOD |
|---|---:|---:|---:|---:|
| G1 | 32,494 | 13,770 | 7,382 | 11 |
| G2 | 68,978 | 30,786 | 16,346 | 11 |

Preview scenes report 24 draw calls including ground. No isolated GPU timing was measured. See `validation.json` for source, tool, texture, image and artifact provenance. Four build attempts across both revisions; support-contact repair and open cooling-cassette face refinement; no child agents or image API calls. Token totals are unavailable, not zero.

The 1,000 m rule is recorded but not enforced yet. The electrical route topology remains undecided; repairable pre-existing inter-zone/off-map transformers are retained as an alternative. G1/TL4 and G2/TL5 are recorded in the candidate contract; the existing promotion policy supplies provisional construction costs and research gates, explicitly labelled in the catalog. No voltage goods, MVA ratings or losses were invented. G2 has a different input voltage, so a physical footprint match does not make it an electrically compatible upgrade.

Revision: G1 geometry is byte-identical to build-v2. G2’s burgundy body band grows from 0.95m to 2.10m, with burgundy cooling-frame caps and fan surrounds, open louvres and a larger display. Both remain 8×8m with unchanged network anchors.

Installation checks: 56 focused factory/anchor/map-placement/save-load checks, 1,313 schema checks and 873 catalog validation checks passed. Exact approved source hashes and installed texture-externalised hashes are recorded in ../../installations/transformers/installed.json. Logical electrical anchors remain metadata rather than inaccurate tile-centred goods ports.
