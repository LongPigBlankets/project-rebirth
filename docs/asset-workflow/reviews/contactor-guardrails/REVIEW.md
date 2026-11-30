# Contactor G1–G4 · guardrail review

New review candidates: `rails-v2` for all four grades. Existing G1–G3 appearance approvals still identify the earlier artifacts; they have not been rewritten to approve these revisions. G4 remains a review candidate.

| Grade | Levels inspected, metres | Correction |
|---|---|---|
| G1 | 3.39, 5.74 | Completed front catwalk returns and a ladder gate. Enlarged the rear landing, moved its ladder opening and guarded the opening with a gate. |
| G2 | 2.22, 6.64 | Completed both platform perimeters, trimmed decks to the vessel and added guarded ladder wells with side-exit gates. Removed three isolated ladder hoops that conflicted with the guards. |
| G3 | 1.65, 2.95, 4.25, 5.55, 6.85, 8.15 | Completed six stair landings and three absorber galleries, added stair midrails, and moved the regenerator bridge and manway to the 4.25m landing. Lowered the rich-liquid pipe to clear the enlarged first landing. |
| G4 | 1.63, 2.91, 4.19, 5.79, 7.39, 8.99, 10.59 | Completed seven stair landings and three converter galleries. Enlarged gallery decks to support return posts and added a gated guard around the low top head. |

## Placement logic

Guards follow exposed deck edges, with top rails, midrails, toe boards and intermediate/end posts. Openings remain at stair-to-gallery and bridge transitions. Ladder openings have closed static gates with visible hinges/latches. Vessel walls close some platform edges; rails do not arbitrarily cross those service approaches. Structural frame beams are not treated as walkable platforms.

The reusable `tools/blender/access_guards.py` constructs explicit edge paths. Its validation raycasts the centre of each generated guard post onto actual deck meshes, including cut-outs, and checks that generated rail endpoints meet posts. Gate jambs and retained stair posts are outside that new automatic post check and were reviewed visually. Every listed level was captured and inspected.

## Validation and cost

| Grade | Blender checks, all LODs | Godot checks | Near triangles | Surfaces | Visible draw-call delta |
|---|---:|---:|---:|---:|---:|
| G1 | 83,033 | 98 | 31,386 | 30 | 60 |
| G2 | 3,916 | 123 | 158,268 | 43 | 86 |
| G3 | 9,270 | 135 | 172,052 | 53 | 104 |
| G4 | 7,431 | 143 | 186,610 | 67 | 130 |

All scoped checks passed; grade triangle/surface budgets remain satisfied. Scene timing includes the renderer and vsync and is not isolated GPU cost.

Static appearance review only: no worker navigation, gate swing animation, fall-protection simulation or structural load certification. The checks target the listed geometry relationships; they are not an exhaustive collision proof. Building envelopes and external connector positions are preserved.

## Artifacts

- [G1: Blender, GLB, sources and provenance](http://127.0.0.1:8734/contactor-g1/g1-rails-v2/source-and-glb.zip)
- [G2: Blender, GLB, sources and provenance](http://127.0.0.1:8734/contactor-g2/g2-rails-v2/source-and-glb.zip)
- [G3: Blender, GLB, sources and provenance](http://127.0.0.1:8734/contactor-g3/g3-rails-v2/source-and-glb.zip)
- [G4: Blender, GLB, sources and provenance](http://127.0.0.1:8734/contactor-g4/g4-rails-v2/source-and-glb.zip)
