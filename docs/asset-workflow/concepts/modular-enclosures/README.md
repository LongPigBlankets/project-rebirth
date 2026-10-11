# Modular enclosure concepts — 5 October 2026

Concepts only; no Blender models, gameplay placement or new material textures were created for enclosures.

The owner confirmed metre dimensions: **1m or 2m wide × 5m high wall panels**, stacked in two lifts for 10m; **5×5m roof tiles** at either height. Widths 2+2+1 close a 5m roof edge. This needs metre-based snapping rather than rounding to the existing 2m building tiles.

| Grade | Wall concept | Reuse in eventual production |
|---|---|---|
| G1 | Timber infill and bracing, dark iron straps | Existing rough timber and wrought iron; no concrete pad |
| G2 | Brick infill in iron frame, upper glazing | Existing shared brick dimensions, bond and textures; do not create another brick style |
| G3 | Steel frame, concrete lower panels, ribbed sheet upper panels | Shared fine concrete, satin steel, rough sheet grey; restrained weathering |
| G4 | Insulated metal cassettes, white/grey skins, dark reveals | Clean enamel, sheet metal and precision alloy fittings; no fictional luminous material |

| Roof grade | Concept | Proposed rise above clear-height datum |
|---|---|---|
| G1 | Timber truss and timber shingles | Up to 1.2m |
| G2 | Corrugated metal sawtooth with glazed northlight | Up to 1.25m |
| G3 | Insulated standing-seam cassette with curved rooflight | Up to 0.8m |

## Proposed assembly contract

- Wall grade and roof grade are independently selectable. Roofs retain the same 5×5m footprint and bearing locations across grades.
- Clear height is measured to the **lowest roof structure**, at 5m or 10m. Roof thickness, trusses and raised glazing sit above that plane, so a 5m machine is not clipped by a rafter. Exterior overall height is therefore higher.
- A 10m wall uses two identical 5m lifts with a positive connection at the 5m seam. The generated roof-sheet inset is schematic, **not a scale drawing**; the 10m frame must be exactly twice the 5m frame in production.
- Panel height includes its share of the seam. Do not add a joint gap that turns two panels into more than 10m. Proposed outer envelope thickness: 0.22m, subject to grade-specific structural design.
- Use one shared post at coincident panel edges, not doubled full posts. A frame owns its corner posts, lift splice and roof bearing; skins attach to it. G1 needs timber bracing and iron ties, not a full modern steel portal hidden under timber colour.
- Roof support spans are explicit 5m bays. A large hall cannot be supported solely by arbitrary thin panel skins. Place posts only in clear structural lanes; reserve machine maintenance and transport routes first. Bracing must stay within the envelope, not diagonally across machine space.
- Roofing repeats within 5×5m. Perimeter eaves, ridge/end caps and downpipes are separate edge treatments, avoiding doubled gutters between adjacent tiles. Interior valley drains need an actual route to the perimeter.
- Leave removable wall openings and roof cutouts for tall chimneys, tanks, conveyors and pipes. Closed panels must never cover active ports, entrances, ladders or maintenance access. No automatic enclosure of 13.75–23.75m process columns with a 10m roof.
- Shared neutral enclosure palette; optional narrow industry trim later. No automatic recolouring of concrete, metal or timber.
- The concepts show visual language. Future production must use exact dimensions, shared brick/concrete textures, credible anchors, weathering rules and collision checks; raster perspective is not dimensional evidence.

## Source and outputs

Generated with the built-in OpenAI image-generation tool, following the owner's earlier explicit preference in this conversation. No Sunburst-wrapper call or repository model-lock change was made. Exact prompts are adjacent. Output hashes are in `provenance.json`. The tool did not provide a model version, token counts or a billed amount; those are recorded as unavailable, not estimated.

- Walls: `output/imagegen/enclosure-walls-g1-g4-v1.png`
- Roofs: `output/imagegen/enclosure-roofs-g1-g3-v1.png`
- Browser review: http://127.0.0.1:8734/enclosure-concepts/
