# Furnace G2 — hot-blast furnace

TL3 · 10×10 m · appearance approved; not installed. [Review gallery](http://127.0.0.1:8734/furnace-g2/).

Two domed regenerative stoves, a primary dust separator and separate cold-blast, insulated hot-blast, fuel-gas, top-gas and flue networks upgrade the approved G1 shaft and charging lift, with exposed ceramic replacing the central brick hearth finish. Large shells use rougher shared sheet steel; fittings use working steel, with dark iron braces and metallurgy-blue bands. The existing refractory maps provide the warm ceramic finish; the shared concrete foundation remains unchanged. The old masonry loading bay is replaced by a sheet-steel hopper with a rolled dark rim, external support legs and a continuous tapered throat into a cut opening in the lift boot. The receiving marker stays in its original position. The exposed ceramic is a stylised presentation of the lining, not a ceramic pressure shell. Dark steel retaining bands remain in place.

Hot-blast stoves store heat in refractory checkerwork and alternate heating/blast duty ([Primetals reference](https://www.primetals.com/en/portfolio/solutions/ironmaking/blast-furnace/hot-blast-stoves/)). This is a compressed game layout; two stoves and the dust pot are not a complete industrial plant or capacity claim. G1 already has a bustle ring; G2 adds explicit regenerative heat-recovery equipment.

All ten G1 markers are exactly preserved, with the same 10×10 m footprint and ventilation docking. Approved G3 remains byte-identical. G3 is the separate TL4 twin-EAF step at 12×10 m; the historical single EAF is not current G2.

Validation: 927 Godot checks passed across G1–G3, including rotated markers, geometry bounds, material maps, LOD budgets and ventilation docking. Seven style-token tests passed. Six saved near-LOD meshes (five service networks and the hopper shell) are manifold with zero nonadjacent triangle intersections; all three builds also check network connectivity and targeted triangle clearances. These tests are scoped geometry checks, not exhaustive physical validation. The author inspected Blender and Godot near/reverse/top views and service close-ups.

| LOD | Triangles | Material surfaces |
|---|---:|---:|
| near | 36,092 | 10 |
| medium | 21,190 | 10 |
| far | 13,148 | 10 |

Costs are measured geometry, not FPS or GPU timings. Predeclared budgets are 55k/30k/16k triangles and 20 surfaces. Build source, brief, contract, kit, texture and artifact hashes plus Blender/Godot versions are in manifest.json. No image generation or child agents were used; exact token usage is unavailable.

Static rest pose only. The ceramic revision (build-v3) is owner-approved and preserved with an artifact-hashed receipt. The hopper revision (build-v5) is also owner-approved. Installation, upgrade/save migration, recipes and operational animation remain separate work. Diagnostic service captures isolate geometry and do not apply the game category tint.

Rebuild with tools/blender/furnace_hotblast_g2.py in background Blender, --kind furnace_g2 --output NEW_DIR --project REPO. Update selection.json, capture using tests/furnace_finishes_review.gd through the render shim, render Blender and service inspection views, then run tools/package_furnace_hotblast_review.py. Preserve old revision directories.
