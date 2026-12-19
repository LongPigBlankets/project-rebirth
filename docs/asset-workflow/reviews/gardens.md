# Garden grades and crop library

Author review of the four installed models against the approved garden concept sheet. Built and imported in G1–G4 order with the shared crop library exported alongside G1. The editable sources live in `art_source/gardens`. Use `tools/asset-build garden_g1` through `garden_g4` to stage replacements.

## Layout and appearance

- Reviewed the structures from the southwest in background Blender and the planted beds in Godot. Captured all three recipe choices for each grade in the game with ordinary daylight and straight pipes on the irrigated plots. Also rendered the distant models in an isolated scene.
- The first two plots have two and four timber beds. G1 occupies the central 3 m square on a 4 m pad. G3 and G4 have two and five pitched spans, respectively, with propped vents, glazed entries, concrete curbs and suspended lights. Widened the luminous strip beyond its housing so the roof view shows when production is active.
- Lowered root vegetables into the soil and staggered dwarf trees beside the drip hoses. At distant zoom simplified foliage retains height differences. Fine crop identification requires a closer view or the recipe picker.
- All three inlet faces have 95 mm radius and 350 mm centre height. G3 uses the offset west cell. The imported faces, markers, simulation ports and matching straight pipes coincide within 1 mm across all quarter turns on level ground. The pump test also sends water through an elbow to a rotated G3.
- The G4 rail carriage travels between ±14 m. Checked clearance over the planted apple trees and below the lights. Recorded a complete pass over fruit using 144 production ticks. The working pose follows progress, with five round trips per harvest. Paused or inactive machinery holds position.

## Runtime costs

Structure triangle and surface counts from the exports include moving equipment and lit strips. Each column gives triangles / surfaces.

| Grade | Near | Medium | Far |
|---|---:|---:|---:|
| G1 | 4,812 / 3 | 252 / 3 | 24 / 1 |
| G2 | 13,756 / 4 | 576 / 3 | 192 / 2 |
| G3 | 7,400 / 9 | 2,704 / 9 | 996 / 8 |
| G4 | 30,752 / 12 | 9,692 / 12 | 3,826 / 11 |

The shared plant library adds two or four visible MultiMesh batches per garden, one per species. G4 has up to 2,760 instances. Timber, soil and metal reuse installed textures. Each working greenhouse adds one unshadowed light. Many simultaneous G4 gardens have not been profiled.

## Verification

Seven headless Godot suites passed with 1,978 checks. The garden asset suite covers imported geometry, harvesting and recipe switches, tree clearance, motion, pauses and saved selection. The other suites cover kitchen and garden production, port heights, catalogue validation, recipe rows, pump production and production UI features.

The installed artwork is ready for owner review. No independent art review was performed.

## Crop detail revision

The approved G1 and G2 concepts show vegetable beds with overlapping, cupped leaves and uneven planting. The original close camera exposed flat triangular foliage, regular pairs and bulbs sitting high above the soil. Compared matching G2 daylight views before and after the revision. Fruit and starches follow the concept's garden style, with no separate crop references in the sheet.

- Added rounded and folded leaf profiles, smooth fruit, attached berries, apple branches and distinct flowers. The near shader uses the game's cloud lighting, plus leaf veins that fade with distance.
- Staggered the planting and varied patch length, height, colour and scale using a seed per building. Scaled root depth leaves the crowns of carrots and onions visible, with much less tuber showing. Raised the simplified foliage origins to account for the deeper roots when zoomed out.
- The near meshes range from 618 triangles for three carrots to 5,464 for a dwarf apple tree. Medium and far budgets remain 54–500 and 28–40 triangles per instance. Each species remains one visible batch. The shared GLB grew from 540,060 to 604,040 bytes. No large-orchard frame timing was taken.
- Captured G2 for all three recipes from two camera positions and checked zoomed-out root crops. The garden asset, kitchen and garden, and port height suites passed 355, 163 and 402 checks respectively. The tests use the generated placement transforms directly because the headless renderer returns identity matrices when reading back MultiMesh transforms.
