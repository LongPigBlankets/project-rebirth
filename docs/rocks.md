# Rocks

The valley's stones are grown by rule (`scripts/rock_library.gd`) from a subdivided
icosphere, in these steps:

1. Noise lumps each one by a fifth to a quarter of its size; water-worn boulders are
   smoother.
2. Noisy planes cut split faces.
3. Each is squashed to its shape's proportions.
4. The foot is flattened, and a third of the stone lies below its origin, so it beds
   into the ground rather than balancing on it.

Some care with the mesh:

- **Winding.** The icosphere is wound counter-clockwise from outside, so triangles are
  added reversed. Godot's front faces are clockwise, and an unreversed stone draws
  inside-out as a hollow shell.
- **Normals are computed by hand**, as area-weighted face normals summed at the
  corners. `SurfaceTool.generate_normals` re-indexes the vertices, so its normals
  would not line up with anything set per vertex.
- **Fracture faces.** A triangle lying wholly on a split plane shades flat with the
  plane's normal, so a fracture reads as a flat facet with a clean edge.
- **Folds.** Pressing lumps flat can fold a sliver over its neighbours; a triangle
  whose winding disagrees with its normals is left out.

| Shape | Proportions | Split faces | Used for |
|---|---|---|---|
| Round | squat, water-worn | 1 soft cut | meadow stones |
| Block | nearly as tall as wide | 5 | meadow stones, hill outcrops |
| Slab | flat | 3 | flat meadow stones |
| Fractured | angular | 7 | meadow stones, hill outcrops |
| Boulder | rounded all over | none | rapids and bank boulders |

Each shape has two or three variants and three detail levels. Near and medium levels
are drawn; `LARGE`, `SMALL` and `PEBBLE` pick subdivisions for boulders and outcrops,
meadow stones and pebbles. Vertex colour carries each vertex's hollow (crevices), a
grain value and its height up the stone.

## Placement

Placement is unchanged from the old sphere stones, and the layouts keep their random
streams, so no stone moved (the hill outcrops have since been bedded differently, below):

- 1,069 meadow stones in small clusters (`meadow_details.gd`). A placement's flatness
  picks the shape: flat ones become slabs, tall ones blocks, the rest round or
  fractured. Tufts are cleared inside each stone's footprint, so grass meets the
  stone and leans over it rather than growing through it (`terrain_layer.gd`
  `stone_footprints`; bushes add their cores to the same mask, see `docs/trees.md`).
- Hill outcrops outside the map: blocks and fractured rock, none of it dark basalt (the
  stone shader's `basalt_share`, 10% elsewhere; a dark slab read as a hole in the
  ridge). Each lies along the hillside (the slope across its own width, with a small
  random lean) and is sunk along it by a third of its radius, then further wherever the
  ground falls away under its rim (a crest, a knoll), until its widest girth is under
  the turf all round. Where that would bury all but a sliver of its crown (a sharp
  crest), there is no outcrop. Earlier they stood level and only a third sunk, so on a slope the
  downhill rim stood clear of the ground; they are also less drawn out than they were
  (1.15 times as long as wide, not 1.3), since a long thin one read as a plank on the
  skyline.
- Rapids and bank boulders in the western river.
- Bank pebbles.

`meadow_details.gd` `add_stones` groups a layer's stones by shape and variant
(`scripts/stone_batch.gd`), one detail batch each. Boulders and outcrops keep their
placement's height: the stone's crown lands where the old sphere's top did, and river
boulders stand a little higher.

## Material

`shaders/stone.gdshader`:

- Each stone takes its own tone from local rock: grey granite, pale grey, warm grey,
  brown sandstone or dark basalt.
- Crystalline grain comes from the rock texture, with relief from it at close range.
- Crevices are darker and hold moss.
- Pale lichen crusts, a hand's breadth across, grow on faces open to the sky, with rare
  orange rosettes.
- Moss grows on tops and at the damp, darker foot.
- A dark, glossy wet skin runs a hand's breadth above the water (where the water field
  is bound).
- The material has a weight for lichen and one for moss: meadow stones carry both,
  outcrops more lichen, river boulders more moss.

## Checks

- `tests/rock_library_test.gd` checks that every shape, variant and level faces
  outward (winding and normals), is bedded below its origin and stays within budget.
- `tests/decoration_test.gd`, `tests/river_detail_test.gd` and
  `tests/landscape_test.gd` cover stone counts, shared meshes and materials, culling,
  and dry hill rock.

The stone material's building-clearing mask defaults to black and applies only
inside the map. An unbound texture reads as white, which once hid every hill outcrop.
