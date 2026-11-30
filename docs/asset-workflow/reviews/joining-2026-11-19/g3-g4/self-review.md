# Joining G3/G4 — author review

Final v7 models follow the approved concept assemblies with engineering corrections recorded in independent-review.md. The author inspected final Blender front views and the final Godot sheet, plus earlier reverse views; the independent reviewer inspected the detailed reverse/mechanism views. G1/G2 remain installed; these two candidates are staged only.

All final preview checks pass: ASSET_CONTRACT_TEST: 36 checks, 0 failures; CANDIDATE_ASSET_TEST: 1275 checks, 0 failures; LEGIBILITY_TEST: 23 checks, 0 failures; LADDER_TEST: 38 checks, 0 failures. Source reopening, source provenance, style coverage and geometry budgets pass. Near/medium/far triangle counts: joining_g3 [78068, 26224, 11608]; joining_g4 [82480, 35728, 20360].

G3 uses horizontal shell rotation with the tailstock engaged; any tilt requires setup withdrawal. G4 shows robot loading the fully retracted car; cleaning/bake-out are operator tended. Both are articulated posed assets, not complete animation cycles. Mean-colour differences among lighter grades are below the advisory target; mandatory terrain contrast and silhouette checks pass. No threshold was relaxed. Exact hashes, source locations and runtime evidence are in review.json.

Capture limitation: the standard Godot close camera clips some tall tips. Full Blender front/reverse views and Godot strategy silhouettes include the complete assets.
