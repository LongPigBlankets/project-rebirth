# Chamber and gasholder material review

All four candidates were approved by the owner on 13 October 2026. No live assets have been replaced. [HTML review](http://127.0.0.1:8734/chamber-gasholder-finishes/).

Chamber G1 now uses shared ForgedIron for the vessel/cast hardware and WorkingSteel for shafts and the winch, with FineConcrete foundation shoes and structural piers. Brick vault, refractory, hot effects and small metallurgy-blue access panels remain. Gas Holder G1 keeps the dark iron character, existing green accents and brick/water seal, with steel guide contacts. G2 separates clean telescoping steel shells from dark supports and green bands. G3 uses satin spheres, dark alloy support/skid components, polished small working surfaces, grey cabinets and green equipment covers. Safety-red relief plumbing remains red. No new texture family was invented.

Recovered gas source: 2f98b17994e6eb674896030c908d7e9c727f4c82. All three baselines rebuilt through the current shared kit with original budgets passing. WorkingSteel was added to gas_storage's explicit family allowlist. G2's initial material split produced 26 surfaces; consistent steel across each moving lift reduced this to 23 without raising its 24-surface cap. Chamber foundation shoes initially retained the old refractory slot; these are now explicitly concrete. Final selection uses build-v4 for all assets. Earlier outputs remain preserved.

Geometry hashes match before/after material assignment. All 12 exported LODs preserve triangle counts and match the baseline world-space vertices bidirectionally within 0.3mm tolerance. 7,927 retained faces passed exact UV/weathering guards. 374 Godot checks passed: imports, finish maps, LOD progression, all marker and moving-root transforms in four rotations and gas surface ceilings. External baseline chamber maps were copied alongside its review snapshot; all referenced image files resolve. Concrete texture scale uses the shared metre-based helper. Gas exports preserve the kit's MATERIAL vertex-colour mode for semantic port bands.

| Asset | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
| Process Chamber G1 | 11,864 / 10 | 6,496 / 10 | 3,952 / 9 |
| Gasholder G1 · water-sealed bell | 11,314 / 17 | 4,742 / 17 | 2,454 / 15 |
| Gasholder G2 · telescoping holder | 14,254 / 23 | 6,118 / 23 | 3,054 / 22 |
| Gas Storage G3 · pressure spheres | 16,304 / 18 | 7,792 / 18 | 3,808 / 18 |

Seven shared style-token unit tests also passed. Blender cross-check renders cover the saved chamber and G3 sphere sources.

Primary-author visual review: ordinary game lighting, isometric and reverse views, medium/far views, old/new comparisons and a common-scale gas ladder. This pass preserves the historical access/support fixes; it does not certify arbitrary dynamic lifting or run new swept-motion checks. Gas tanks remain articulated rest-pose assets. Shared reflection lighting makes upper metal surfaces brighter than their lower hemispheres; colour is not baked into the steel maps. Blender source keeps token-driven category materials; Godot applies industry colours during review as it does in the factories.

Hashes for source, packed textures, baseline and refreshed Blender/GLB files are recorded in the per-asset manifests, with Blender/Godot versions. Exact agent tokens unavailable; no subagents or image API calls. Reproduction: regenerate recovered gas baselines with the archived builder and current --project kit; run tools/blender/chamber_gasholder_finishes.py --asset ID --source BASELINE_DIR --output NEW_DIR; update selection.json; run tests/chamber_gasholder_finish_review.gd with the review directory and capture destination; then package with tools/package_chamber_gasholder_review.py.

![Gas holder ladder](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/chamber-gasholder-finishes/godot-v2/gasholder-ladder.png>)
