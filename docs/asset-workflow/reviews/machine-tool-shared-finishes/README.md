# Machine Tool G1–G4 — reusable material pass

All four grades have been rebuilt and rendered with the shared finish library. The G1–G4 isometric row uses the same camera, scale, reflection environment and industry tint. The HTML page switches between new and previous approved materials and exposes reverse, plan and actual-game views. These are new staged material variants, not automatic replacements for the approved originals or the installed G3.

G1 retains its TL2 orange wear, brass, wood and leather, with revised dark iron and a fine concrete pad. G2 gets cleaner orange enamel, dark machinery, brighter working metal and a rough coated cabinet. G3 separates the precision table/workpiece and rollers from dark drive bodies, satin services and cabinet coatings. G4 keeps the approved metal-role layout, receives the shared concrete pad, and no longer changes UVs/weathering on unrelated materials. Abrasives, glass, timber, brick and semantic colours are preserved.

## Shared implementation

Eight labelled roles are available through `industrial_finishes.apply`: SatinSteel, DarkAlloy, PolishedMetal, SheetGrey, CleanEnamel, CoatedCabinet, ForgedIron and FineConcrete. The explicit allowlist now covers thirteen industrial families. This makes roles eligible; it does not retexture those other families automatically. Portable packed maps work in Blender, GLB and sprite renders. `review_render.py --finish-environment --industry manufacturing` provides the reusable matched presentation.

UV and neutral-weathering edits are restricted to polygon corners using changed material slots. Shared POINT vertices bordering untouched faces are protected; semantic colours survive; shared meshes are copied before mutation; repeated application is a no-op. Regression checks cover all these cases. Power-factory normal overrides now honour `preserve_finish`, matching authored roughness preservation. Workshop, power and retort factory integration checks pass on actual imported maps.

The owner permits extra authoring triangles where needed, followed by later runtime simplification/LOD work. No triangle increase was needed here. Geometry-authoring functions and topology remain unchanged; only material assignment and dispatch changed. G2/G3 surface counts decrease through reuse within moving assemblies. No working animation or new collision-certification claim is made.

## Material reference review

The inspected shaft-transmission v2 and beam-engine v2 generation records identify `gpt-image-2.5-sunburst-2026-09-08`. The machining image is the existing built-in OpenAI reference, not relabelled as Sunburst. Source paths and hashes are in `reference-evidence.json`. These images inform appearance; exact physical roughness cannot be recovered from their lighting.

**Concrete:** the machining reference shows warm aggregate, seams and localized dirt. The old shared concrete was an untextured flat colour. The new FineConcrete adds a brighter neutral-warm base and restrained aggregate normal/roughness variation. It is deliberately subtle at strategy scale. It does not yet reproduce panel seams, chipped silhouettes or localized oil stains; those require face-aware overlays or geometry, not simply more noise.

**Dark iron:** the Sunburst references distinguish soft dark cast/forged surfaces from brighter shafts and worn edges. The existing iron texture contains large dark corrosion patches and coarse pits, and the runtime polish clamp can make it read oily. ForgedIron provides fine pitting, restrained variation and preserved roughness for G1; G2+ use the alloy/working-metal distinction. This first pass does not claim to reproduce the reference's per-edge wear or hand-forged shape irregularities.

**Brick:** the existing map already has rich brick, mortar and weathering detail. The Sunburst references gain more from correct course scale, wrapped corners, mortar relief and local dirt than from replacing its colour map. The current map has strong dark patches and some apparent baked cavity shading. Next masonry pass should establish real course dimensions, separate clean brick from local soot, reduce repeated patches, and add edge/chipped geometry only where visible. No global brick replacement was made: the machining module's existing brick pedestals stay untouched by this material pass.

## Validation and runtime

The final full-ladder preview passes 22 contract, 1,007 candidate, 23 legibility and 38 ladder checks: 1,090 total. The prior G2 ground-contrast failure is resolved under the unchanged threshold. Shared palette warnings remain.

The original runtime monitor returned stale zero deltas for some visible models. The capture now reads direct viewport visible-plus-shadow counters after explicit shown/hidden renders, and refuses non-positive deltas. The final values below are measured in the real paused game scene, Apple M5 Pro / Compatibility, not isolated GPU times.

| Grade | TL | Near / medium / far triangles | Near surfaces | Additional draws / limit |
|---|---:|---|---:|---:|
| G1 | 2 | 23,834 / 11,330 / 5,670 | 18 | 90 / 128 |
| G2 | 3 | 23,358 / 11,186 / 5,986 | 17 | 85 / 128 |
| G3 | 4 | 27,914 / 10,630 / 5,974 | 22 | 110 / 128 |
| G4 | 5 | 22,584 / 9,980 / 6,756 | 23 | 115 / 128 |

GLBs embed textures for portability; installation should deduplicate shared maps. Texture-memory totals in runtime.json are whole-scene observations, not isolated asset memory. No installation occurred in this pass. Earlier approved artifacts remain intact.

Saved evidence includes the complete preview report, runtime measurements, mixed-surface regression, factory integration checks, geometry-function comparison and usage ledger. Earlier preview attempts are preserved in the workspace: the direct-counter first attempt failed a Godot API signature check and was corrected before the final passing run. Builder/reviewer token totals are unavailable; no child agents or new image generations were used.
