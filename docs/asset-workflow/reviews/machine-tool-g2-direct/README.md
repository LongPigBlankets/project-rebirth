# Machine Tool G2 — larger mill revision

G1 g1-08 is approved and frozen. G2 g2-13 is user-approved; see approval.json. The prior g2-08 was rejected for insufficient differentiation; it remains available for comparison. This revision was built and reviewed by the primary assistant without subagents. No live game assets were replaced.

[Open gallery](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/index.html) | [Blender source](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/artifacts/machine_tool_g2.blend) | [GLB](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/artifacts/machine_tool_g2.glb)

| Approved G1 | Previous G2 | Revised G2 |
|---|---|---|
| ![G1](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/approved-g1/g1-iso.png) | ![Previous](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/render-08/g2-iso.png) | ![Revised](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/render-13/g2-iso.png) |

The central mill is 40% wider and 25% taller/deeper around the floor datum: table length 1.30 → 1.82 m, cast-column top 2.60 → 3.175 m, plinth 1.40 × 0.32 × 1.70 → 1.96 × 0.40 × 2.125 m. Its centre shifts 0.25 m west to preserve clearance to the shaper. Equal vertical/depth scaling keeps the arbor and its bored bearings circular, with updated moving-group pivots. The 0.90 m table travel is retained. These dimensions follow the user's larger-machine revision to the original scoped brief; see [revision brief](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/revision-brief.json).

The main cast column now uses the existing manufacturing orange, giving the larger machine enough ground contrast in the actual game capture. The other cast components remain machine grey. The mill drive and countershaft are retargeted to the new size, with supports behind the relocated coolant tank. The shaper's upper pulley now aligns with its belt plane. The mill lamp has an external side bracket and its whole pole, shade and cable clear the machinery. The shaper lamp now has a bracket at the machine body. The lamp supply was routed around the rear of the transmission after a mesh audit detected an intersection.

| Measure | Previous G2 | Revised G2 | Limit |
|---|---:|---:|---:|
| Near triangles | 23,390 | 23,358 | 24,000 |
| Medium triangles | 11,170 | 11,186 | 12,000 |
| Far triangles | 5,994 | 5,986 | 6,000 |
| Near surfaces | 19 | 19 | 24 |
| Visible draw-call delta | 95 | 95 | 128 |

Strict source/export, material coverage, triangle and surface checks pass. Godot passes 22 contract, 482 candidate and 11 legibility checks. G1→G2 strategy silhouette difference is 21.1% versus the unchanged 20% minimum. Material era and accent count pass the progression rule; hero growth by maximum dimension is False. Visual differentiation remains a user review decision. Far LOD has 14 triangles of headroom. Shared industry-palette warnings remain. Runtime draw counts were measured in the paused strategy scene on Apple M5 Pro/gl_compatibility; they are not isolated GPU timings.

Saved-mesh self-review passes 6,684 lamp/cable-versus-machinery pairs and 192 belt/guard pairs across all LODs. The lamp checks omit only the dedicated attachment brackets and the shaper cable's intended body termination. Six sampled motion checks also pass: 19 table poses across 0.90 m; 19 shaper poses across 0.45 m; 18 arbor rotations; 18 line-shaft rotations; 15 raised-hook jib poses over 20–160 degrees; 21 unloaded trolley positions across 0.50–3.34 m. Intentional cutter/workpiece, sliding-guide and belt/pulley contacts are excluded. This is a targeted surface-intersection audit, not continuous collision or containment certification. Working animation, simultaneous cycles, loaded crane sweeps and hose deformation remain unimplemented.

The existing jib remains 3.50 m long with top at 4.43 m. Pick radii are 3.235 m (infeed), 2.120 m (mill) and 3.312 m (shaper). All five fixed connector coordinates, the 5×3 footprint and strict budgets are retained. Approved G1 and G3/G4 source functions were checked unchanged against commit 31c573b. The original G2 Sol version and OpenAI reference remain in the gallery.

The ledger records 13 build attempts and 6 build failures in this direct G2 experiment; the latest revision included a sandbox launch failure and a transform-baking failure before successful builds. A successful export was then repaired for lamp clearance, and another for runtime contrast. Agent token totals are unavailable. There was no new image generation or independent agent review.

Evidence: [original scoped JSON](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/concepts/brief.json), [revision brief](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/revision-brief.json), [mesh audit](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/audit-g2-13.json), [pair comparison](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/ladder-pair.json), [Godot report](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/worktree/.asset-image/direct/previews/g1-g2-13/preview-report.json), [provenance](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/provenance.json), [G1 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/g1-approval.json). Builder, kit, texture and tool hashes are retained in the source manifests. Branch: `asset-pilot/machine-tool-g2-direct`.
