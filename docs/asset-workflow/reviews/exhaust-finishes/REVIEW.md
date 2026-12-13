# Exhaust G1–G2 finishes

Status: owner-approved appearance; not installed; candidates saved separately from installed files. [Open gallery](http://127.0.0.1:8734/exhaust-finishes/).

G1 keeps the substantial brick base and three capped stacks, now using the shared dark forged iron and concrete, with working steel on handles/controls. Brick UVs and texture identity are preserved.

G2 keeps the tall, tapered steel shells, curved welded header and open sooted mouths. Large welded shells use SatinSteel; the header remains PolishedMetal. Ladder/structural anchors use DarkAlloy, smaller fittings use satin. No new general-purpose finishes were introduced. The existing soot mask and cylindrical UVs are retained, with the clean part of its colour/roughness/metalness bake matched to satin steel. Two existing 512×256 contextual maps are replaced, rather than adding texture slots.

The first pure-polish candidate reflected the dark lower sky and looked too dark in Godot. This revision uses the existing satin role on the tall shells. A separate factory bug multiplied the already-authored soot roughness by the generic metal polish clamp. The factory now preserves Chimney_RimSoot roughness; this narrow runtime fix also applies to the installed legacy chimney. No global lighting change.

## Contract and checks

- 6×6 m footprint, same heights and all original marker transforms. Single south inlet at (0,3.2,3), tested in four rotations.
- Actual approved Ventilation G1/G2 GLBs are assembled with their corresponding exhausts in review; both mating markers coincide in all four rotations.
- All six LOD meshes retain exact baseline triangle totals. Source object geometry and transforms are unchanged; exported point clouds match bidirectionally within 0.3 mm.
- Unchanged surface UV/weathering is asserted corner by corner. Concrete alone receives the shared metre-scaled UVs; changed metal alone receives reduced weathering and tighter map scale.
- 141 Godot checks passed with no failures: imports, bounds, opacity, shared maps, counts, LOD reduction, full marker parity, docking and preservation of soot roughness through the game factory. Seven style-token tests passed.
- Author reviewed Godot isometric/reverse/top, before-after and connected pairs, plus Blender cross-checks. No independent reviewer or new animation certification.

| Asset | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
| G1 · Rudimentary Exhaust | 12,138 / 5 | 5,878 / 5 | 2,218 / 4 |
| G2 · Exhaust Chimneys | 9,824 / 6 | 4,996 / 6 | 2,160 / 6 |

G1 rises from four to five near/medium material surfaces because concrete and controls are now distinct; far remains four. G2 rises from five to six. No geometry, lights, particles or per-frame update code added. Counts and embedded texture bytes are in manifest.json; these are measured asset costs, not FPS/GPU timing claims. Installation should deduplicate shared textures.

These remain passive exhaust outlets with the existing capacity, not filters. No new performance bonus, gameplay grade, recipe or connection rule was introduced. G1 TL2 / G2 TL3 denotes the visual material era for this review only.

## Reproduction and saved files

Run tools/blender/exhaust_finishes.py using background Blender with -- --asset exhaust_tower or exhaust_chimneys --output NEW_DIR. Baseline editable files live in art_source/steelworks/exhaust; runtime baselines in assets/buildings/steelworks/exhaust. Current candidates are build-v2; prior revisions remain saved. Update selection.json, run tests/exhaust_finishes_review.gd through the render shim, then tools/blender/review_render.py for Blender angles and tools/package_exhaust_review.py.

Hashes cover the baseline Blender/GLB pairs, builder, brief, shared helpers/tokens, packed textures, exported artifacts, runtime factory and captures. Exact assistant tokens unavailable; no child agents or image API calls.
