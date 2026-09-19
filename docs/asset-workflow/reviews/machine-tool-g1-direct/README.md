# Machine Tool G1 — direct reference build

Built by the primary assistant, without subagents, in a separate worktree. The existing Sol ladder remains preserved. Candidate only; not promoted into the game.

[Open comparison gallery](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/index.html) · [Blender source](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/artifacts/machine_tool_g1.blend) · [GLB](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/artifacts/machine_tool_g1.glb)

| Reference | Previous Sol G1 | Direct G1 |
|---|---|---|
| ![OpenAI reference](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/review/reference.png) | ![Sol](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/review/sol/g1-iso.png) | ![Direct](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/review/final/g1-iso.png) |

The direct build follows the reference’s open lathe bed, rounded headstock, cone pulley, exposed change wheels, tall line-shaft posts and curved guards. It adds real spindle bores, a separate drill work zone, moving saddle coolant swan, treadle grindstone, roller handling and an open chip hopper/outlet. Its cast iron still reads darker and rougher than the reference’s machined steel. The reference is visual guidance, not an engineering drawing.

| Measure | Previous Sol G1 | Direct G1 | Limit |
|---|---:|---:|---:|
| Near triangles | 13,704 | 23,834 | 24,000 |
| Medium triangles | 7,168 | 11,330 | 12,000 |
| Far triangles | 4,844 | 5,670 | 6,000 |
| Near surfaces | 18 | 18 | 24 |
| Visible draw-call delta | 90 in prior capture | Inconclusive (reported 0) | 128 |

The extra shape detail costs 74% more near triangles than Sol G1, with only 166 triangles of near-budget headroom. This is a visual comparison, not evidence that one model is cheaper or better overall. Token totals are unavailable. Seven direct build invocations included three triangle-budget failures and subsequent geometry repairs.

Validation: strict source, export, LOD, material and coverage checks pass. Godot reports 22 contract, 240 candidate and 5 legibility checks passed. Shared industry-palette separation warnings remain. Runtime capture completed, but its zero visibility delta is not credible evidence of free rendering; the runtime-cost gate needs a trustworthy remeasurement before production acceptance. Whole-scene frame times are not per-asset GPU cost.

Targeted self-review used evaluated saved meshes: 25 saddle poses over 1.20 m travel, 7 drill poses over 0.12 m downfeed, and 12 rotation samples each for the lathe spindle and overhead shaft. No surface intersections were found against the selected obstacles after correcting a cone-pulley/bearing overlap. Four selected stationary interface checks also found none. This is neither independent engineering review nor exhaustive collision certification. Surface BVH checks do not prove absence of containment or collisions between samples. Cutter/workpiece, belt/pulley and flexible hose contacts are deliberately excluded. Working animation, belts/gearing and hose deformation remain unimplemented.

Fixed five connector coordinates, 5×3 footprint and 4 m height limit are retained. The drill column is at (1.62, -0.55) in X/Z, a small layout adjustment. The overhead shaft is at 3.30 m. Chip elevation is a represented powered lift, not an uphill gravity pipe. G2–G4’s 20 builder functions are AST-identical to the preserved branch.

Evidence: [self-review](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/review/audit-g1-07.json), [provenance](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/provenance.json), [build report](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/artifacts/build-report.json), [source check](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/artifacts/source-check.json), [Godot report](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g1-direct/worktree/.asset-image/direct/previews/g1-07/preview-report.json). Source manifests retain builder, brief, kit, textures and tool versions. Branch: `asset-pilot/machine-tool-g1-direct`.
