# Trough conveyor ladder

[HTML review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/trough-conveyors/index.html>) · [Motion](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/trough-conveyors/build-v5/bulk-motion.mp4>)

![G1–G4 isometric row](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/trough-conveyors/build-v5/godot/ladder.png>)

Four candidate straight belts, G1/TL2 to G4/TL5. Shared flat-kit frames, drives, materials and animation helper; a flat moving belt, full-length raised frame sides with rounded lower corners, and capped dust connections. Single width only; regular lumpy, granular or powder goods. No paired trough. The ground-centred pivot, 2×4m reserved footprint and 0.8m seam height stay fixed throughout. The 0.8m-wide belt stays flat at 0.8m. Stationary channel walls reach 1.13m; their 0.14m-radius lower corners leave 0.58m of exposed flat belt between them. The rim stiffener reaches 1.1375m. Both side profiles are identical from Z=-2m to Z=+2m. Dust hoods vary by grade within a 1.4m vertical envelope.

| Grade | TL | Near triangles | Medium | Far | Surfaces |
|---|---|---:|---:|---:|---:|
| G1 | TL2 | 2,400 | 1,940 | 1,620 | 5 |
| G2 | TL3 | 2,820 | 2,096 | 1,608 | 5 |
| G3 | TL4 | 4,852 | 2,548 | 2,060 | 7 |
| G4 | TL5 | 5,092 | 2,684 | 2,148 | 8 |

1,559 geometry/UV checks and 489 runtime checks passed. Geometry tests cover belt surface intersections against other editable parts, excluding intentional return-idler contact; manifold topology; level carrying plane and identical raised-side profiles at both ends; UV travel forward on the carrying run and backward on return. Runtime tests cover every grade/LOD, size/form restrictions, dimensions, rotated ports, shader phases and budget limits. Actual renderer draw counts are in runtime-checks.json. Far LOD remains relatively detailed because its support geometry is retained; later mesh consolidation can reduce it.

Primary-author review inspected all four grade isometrics, the low reverse support views, G1/G4 detail, Blender ladder and the bulk animation. No unresolved belt/frame intersections were detected. Visual samples are lightweight preview props with explicit movement, not a granular solver. Plain rollers have no visible rotational markings or separate rotational physics. The dust necks are capped, not connected to active extraction.

Owner correction: raise the frame sides while keeping the rolling belt level, and maintain a constant U height end to end. This build removes the varying U-shaped moving belt and its cradles. The approved flat-kit belt and slider bed are reused; curved fixed sheets mount to raised frame posts. The sheets stop just above the belt and never enter the return loop. The full-length sidewall cross-sections are explicitly checked for equal height and shape at both ends. Dust hoods are supported outside the sidewalls. The preview goods again travel on the flat 0.8m carrying plane. G3/G4 covers are now chevron arrowheads pointing downstream (+Z), with extraction necks on the solid central portion and legs under the broad sides. Previous versions remain available for comparison.

Absolute capacity, power consumption, physical load simulation and continuous route construction remain deferred. Relative throughput multipliers 1/3/6/12 are inherited as design data, not balanced simulation. No installed trough entries until visual approval. Eight approved flat variants were installed separately and passed 136 placement/save-load/factory checks plus 911 catalog checks.

[Brief and engineering reference](BRIEF.md). No paid image calls or child agents. Exact token consumption is unavailable; usage ledger records null rather than guessing. Source/texture/artifact hashes are in the build manifest and validation.json.
